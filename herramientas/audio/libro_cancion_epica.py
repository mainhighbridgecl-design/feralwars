"""Tercera música del libro: «Crónica de las Bestias», obra épica para orquesta y coro.

Pieza original con aire de gran epopeya de fantasía: tema modal (dórico) en flauta,
canción tranquila de los primeros días en violín solo, tema heroico en las trompas,
la guerra con metales graves, trémolos y tambores, el clímax con toda la orquesta y
el coro, y un epílogo que termina en re mayor.

Renderiza con muestras de orquesta reales (VSCO 2 CE, CC0) por orquesta.py; el coro
sale de FluidR3_GM (MIT) por FluidSynth.

Uso: python3 herramientas/audio/libro_cancion_epica.py
Escribe juego/audio/musica/libro_epica.ogg (y wav/mp3 en /tmp/libro_cancion).
"""
import os
import random
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import orquesta as oq  # noqa: E402

RAIZ = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
SALIDA = os.path.join(RAIZ, "juego", "audio", "musica", "libro_epica.ogg")
TMP = "/tmp/libro_cancion"
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
BPM = 70.0
NEGRA = 60.0 / BPM
rnd = random.Random(11)

NOTAS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def nota(n):
    b = NOTAS[n[0]]
    i = 1
    while i < len(n) and n[i] in "#b":
        b += 1 if n[i] == "#" else -1
        i += 1
    return b + 12 * (int(n[i:]) + 1)


def frase(texto):
    """'D5:1.5 E5:.5 r:1' -> [(inicio en negras, midi|None, dur)]"""
    out, t = [], 0.0
    for tok in texto.replace("|", " ").split():
        n, d = tok.split(":")
        out.append((t, None if n == "r" else nota(n), float(d)))
        t += float(d)
    return out


# acordes: notas (sin octava) de abajo hacia arriba
ACORDES = {
    "Dm": "D F A", "C": "C E G", "Bb": "Bb D F", "G": "G B D", "A": "A C# E", "Asus": "A D E",
    "F": "F A C", "Gm": "G Bb D", "Eb": "Eb G Bb", "D": "D F# A", "Bm": "B D F#", "Em": "E G B",
    "A7": "A C# G",
}


def voces(ac, bajo_oct, arriba_desde):
    """Fundamental en bajo_oct y el acorde cerrado desde la nota midi arriba_desde."""
    nombres = ACORDES[ac].split()
    raiz = nota(nombres[0] + str(bajo_oct))
    alto = []
    for n in nombres:
        m = nota(n + "0")
        while m < arriba_desde:
            m += 12
        alto.append(m)
    return raiz, sorted(alto)


# ------------------------------------------------------------------ instrumentos

def calibrar(ins, m, vel=90):
    a = ins.nota(m, vel, 1.0)
    rms = float(np.sqrt((a[: int(0.9 * oq.SR)] ** 2).mean())) + 1e-6
    ins.gan *= 0.1 / rms
    return ins


def cargar():
    I = {}
    def nuevo(clave, sfz, m, ataque, suelta, vel=90):
        I[clave] = calibrar(oq.Instrumento(sfz, ataque, suelta), m, vel)
    nuevo("vln", "ViolinEnsSusVib.sfz", 74, 0.16, 0.7)
    nuevo("vla", "ViolaEnsSusVib.sfz", 62, 0.18, 0.7)
    nuevo("vc", "CelloEnsSusVib.sfz", 50, 0.18, 0.7)
    nuevo("cb", "ContrabassSusVB.sfz", 38, 0.2, 0.7)
    nuevo("vln_tr", "ViolinEnsTrem.sfz", 74, 0.12, 0.6)
    nuevo("vc_tr", "CelloEnsTrem.sfz", 50, 0.12, 0.6)
    nuevo("vln_sp", "ViolinEnsSpic.sfz", 69, 0.004, 0.25)
    nuevo("vc_sp", "CelloEnsSpic.sfz", 50, 0.004, 0.25)
    nuevo("solo", "SViolinVib.sfz", 76, 0.09, 0.6)
    nuevo("fl", "FluteSusVib.sfz", 74, 0.06, 0.5)
    nuevo("ob", "OboeSusVib.sfz", 72, 0.05, 0.4)
    nuevo("cl", "ClarinetSus.sfz", 65, 0.06, 0.4)
    nuevo("fg", "BassoonSus.sfz", 50, 0.06, 0.4)
    nuevo("cor", "FHornSus.sfz", 62, 0.07, 0.6)
    nuevo("tpt", "TrumpetSus.sfz", 69, 0.04, 0.5)
    nuevo("tbn", "TromboneSus.sfz", 50, 0.05, 0.6)
    nuevo("tuba", "TubaSus.sfz", 38, 0.06, 0.6)
    nuevo("arpa", "Harp.sfz", 62, 0.002, 2.5)
    nuevo("timp", "Timpani.sfz", 43, 0.001, 2.0, 100)
    nuevo("timp_r", "TimpaniRolls.sfz", 43, 0.15, 1.5)
    I["perc"] = oq.Instrumento("GM-StylePerc.sfz", 0.001, 3.0)
    nuevo("glock", "Glockenspiel.sfz", 79, 0.001, 2.0)
    return I


# sitio en el escenario y cuánta sala
SITIO = {
    "vln": (-0.5, 0.34), "vln2": (-0.2, 0.34), "vla": (0.12, 0.34), "vc": (0.38, 0.32), "cb": (0.55, 0.3),
    "vln_tr": (-0.4, 0.34), "vc_tr": (0.4, 0.32), "vln_sp": (-0.35, 0.3), "vc_sp": (0.35, 0.3),
    "solo": (-0.15, 0.36), "fl": (-0.12, 0.4), "ob": (0.06, 0.4), "cl": (-0.05, 0.4), "fg": (0.15, 0.4),
    "cor": (-0.32, 0.42), "tpt": (0.22, 0.38), "tbn": (0.42, 0.38), "tuba": (0.5, 0.36),
    "arpa": (-0.62, 0.42), "timp": (0.0, 0.42), "timp_r": (0.0, 0.42), "perc": (0.12, 0.45),
    "glock": (0.3, 0.45),
}


class Obra:
    def __init__(self, I, segundos):
        self.I = I
        self.mx = oq.Mezcla(segundos)
        self.coro = []  # (t seg, midi, dur seg, vel)

    def t(self, compas, negra=0.0):
        return (compas * 4 + negra) * NEGRA

    def toca(self, parte, compas, negra, m, dur_negras, vel, cresc=(1.0, 1.0), nivel=1.0,
             legato=True, ins=None, ataque=None, suelta=None, sitio=None):
        ins = self.I[ins or parte]
        d = dur_negras * NEGRA + (0.09 if legato else 0.0)
        a = ins.nota(m, vel, d, cresc, ataque=ataque, suelta=suelta, desafina=rnd.uniform(-4, 4))
        pan, rev = SITIO[sitio or parte]
        tt = self.t(compas, negra) + rnd.uniform(-0.008, 0.012)
        self.mx.poner(a, max(0.0, tt), pan, rev, nivel)

    def melodia(self, parte, compas, texto, vel, nivel=1.0, oct_=0, arco=True, **kw):
        """Toca una frase; arco=True le da forma (crece hacia el medio, baja al final)."""
        notas = frase(texto)
        largo = notas[-1][0] + notas[-1][2]
        for x, m, d in notas:
            if m is None:
                continue
            u = x / max(1e-6, largo)
            forma = 0.86 + 0.24 * np.sin(np.pi * u) if arco else 1.0
            c = (0.9, 1.12) if d >= 2 else (1.0, 1.0)
            self.toca(parte, compas, x, m + 12 * oct_, d, vel * forma + (6 if d >= 1.5 else 0), c, nivel, **kw)

    def colchon(self, compas, acordes, partes, vel, nivel=1.0, cresc=(1.0, 1.0), coro=0):
        """Acordes largos en cuerdas (y coro). acordes: lista por compás, 'Dm' o 'Bb C'."""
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
                    for m in alto_c + [alto_c[0] + 12]:
                        self.coro.append((self.t(compas + i, neg), m, largo * NEGRA + 0.15, coro))


def cuerdas_normales(raiz, alto):
    return {"cb": [raiz], "vc": [raiz + 12], "vla": [alto[0], alto[1]], "vln:vln2": [alto[2], alto[0] + 12]}


def cuerdas_suaves(raiz, alto):
    return {"cb": [raiz], "vc": [raiz + 12], "vla": [alto[0] + 12 if alto[0] < 60 else alto[0], alto[2]]}


def componer(I):
    o = Obra(I, 178)
    # ---------------- A. Prólogo (compases 0-9): pedal grave, arpa y el tema en la flauta
    A0 = 0
    for c in range(2):
        o.toca("cb", A0 + c, 0, nota("D2"), 4, 52, (0.6, 1.0) if c == 0 else (1, 1))
        o.toca("vc", A0 + c, 0, nota("D3"), 4, 48, (0.5, 1.0) if c == 0 else (1, 1))
        o.toca("vla", A0 + c, 0, nota("A3"), 4, 42, (0.4, 1.0) if c == 0 else (1, 1))
    o.toca("timp_r", A0, 0, nota("D2"), 6, 38, (0.3, 0.9))
    for k, n in enumerate("D3 A3 D4 F4 A4 D5 A4 F4".split()):
        o.toca("arpa", A0 + 1, k * 0.5, nota(n), 2, 64 - k * 2, legato=False)
    T1 = ("D5:1.5 E5:.5 F5:1 A5:1 | G5:1.5 F5:.5 E5:1 C5:1 | D5:2 F5:1 D5:1 | E5:3 C5:1 |"
          "D5:1.5 E5:.5 F5:1 A5:1 | B5:2 A5:1 G5:1 | F5:1 G5:1 E5:1 C5:1 | D5:4")
    AC1 = ["Dm", "C", "Bb", "C", "Dm", "G", "Bb C", "Dm"]
    o.melodia("fl", A0 + 2, T1, 74, nivel=1.15)
    o.colchon(A0 + 2, AC1, cuerdas_suaves, 46, 0.85)
    for i, ac in enumerate(AC1):
        raiz, alto = voces(ac.split()[0], 3, 55)
        notas = [raiz, raiz + 7, raiz + 12, alto[1] + 12, alto[2] + 12, alto[1] + 12]
        for k, m in enumerate(notas):
            o.toca("arpa", A0 + 2 + i, k * 0.66, m, 1.5, 52 + (8 if k == 0 else 0), legato=False, nivel=0.8)
    # el oboe contesta en los últimos compases
    o.melodia("ob", A0 + 8, "r:2 A4:1 C5:1 | A4:4", 60, nivel=0.7)

    # ---------------- B. Los primeros días (10-17): violín solo, clarinete, arpa, fa mayor
    B0 = 10
    ACB = ["F", "C", "Dm", "Bb", "F", "Bb", "Gm C", "F"]
    SOLO = ("C5:1 F5:1 G5:1 A5:1 | G5:1.5 F5:.5 E5:1 C5:1 | D5:1 F5:1 A5:1 G5:1 | F5:3 D5:1 |"
            "C5:1 F5:1 G5:1 A5:1 | Bb5:1.5 A5:.5 G5:1 F5:1 | D5:1 G5:1 E5:1.5 G5:.5 | F5:4")
    CONTRA = "A4:4 | G4:4 | F4:4 | D4:2 F4:2 | A4:4 | D5:2 Bb4:2 | Bb4:2 C5:2 | A4:4"
    o.melodia("solo", B0, SOLO, 82, nivel=1.1)
    o.melodia("cl", B0, CONTRA, 62, nivel=0.75, oct_=-1)
    o.colchon(B0, ACB, cuerdas_normales, 50, 0.75)
    for i, a in enumerate(ACB):
        for k, ac in enumerate(a.split()):
            raiz, alto = voces(ac, 3, 57)
            pat = [raiz, raiz + 7, raiz + 12, alto[1] + 12]
            pasos = 8 // len(a.split())
            for j in range(pasos):
                o.toca("arpa", B0 + i, k * (4 / len(a.split())) + j * 0.5, pat[j % 4], 1.2, 58, legato=False, nivel=0.75)
    o.toca("glock", B0 + 7, 0, nota("A6"), 1, 50, legato=False, nivel=0.5)
    o.toca("glock", B0 + 7, 1, nota("F6"), 1, 46, legato=False, nivel=0.5)

    # ---------------- C. Se alza (18-25): ostinato, timbales y el tema heroico en las trompas
    C0 = 18
    ACC = ["Dm", "Dm", "Bb", "C", "Dm", "F", "Gm", "A"]
    H = ("D4:1.5 A4:.5 A4:2 | G4:1 F4:1 G4:1 A4:1 | Bb4:2 A4:1 G4:1 | G4:3 E4:1 |"
         "D4:1.5 A4:.5 A4:2 | C5:1 Bb4:1 A4:1 F4:1 | G4:1 A4:1 Bb4:1 D5:1 | C#5:3 E4:1")
    for i, ac in enumerate(ACC):
        raiz, alto = voces(ac, 2, 57)
        crece = i / 7.0
        pat = [raiz + 24, raiz + 31, raiz + 36, raiz + 31] if raiz + 36 <= 86 else [raiz + 12, raiz + 19, raiz + 24, raiz + 19]
        for j in range(8):
            o.toca("vln_sp", C0 + i, j * 0.5, pat[j % 4], 0.45, 70 + 25 * crece + (10 if j % 2 == 0 else 0), legato=False, nivel=0.8)
            o.toca("vc_sp", C0 + i, j * 0.5, raiz + 12 if j % 2 == 0 else raiz + 19, 0.45, 72 + 25 * crece, legato=False, nivel=0.8)
        o.toca("cb", C0 + i, 0, raiz, 4, 60 + 25 * crece)
        o.toca("timp", C0 + i, 0, raiz + 12 if raiz < 40 else raiz, 1, 70 + 30 * crece, legato=False)
        o.toca("timp", C0 + i, 2.5, raiz + 12 if raiz < 40 else raiz, 0.5, 55 + 30 * crece, legato=False)
        o.toca("timp", C0 + i, 3, raiz + 19 if raiz + 19 <= 55 else raiz + 7, 1, 60 + 30 * crece, legato=False)
        o.toca("vla", C0 + i, 0, alto[0], 4, 50 + 20 * crece, nivel=0.7)
        o.toca("vla", C0 + i, 0, alto[2], 4, 50 + 20 * crece, nivel=0.7)
    o.melodia("cor", C0, H, 92, nivel=1.25)
    o.melodia("cor", C0, H, 84, nivel=0.9, oct_=-1)
    o.melodia("fg", C0 + 4, " | ".join(H.split("|")[4:]), 70, nivel=0.7, oct_=-1)
    # en la segunda mitad entran los violines arriba con notas largas
    o.colchon(C0 + 4, ACC[4:], lambda r, a: {"vln:vln2": [a[0] + 12, a[2] + 12]}, 60, 0.8, (0.8, 1.15))
    o.toca("perc", C0 + 6, 0, 50, 8, 90, legato=False, nivel=1.2)  # platillo que crece

    # ---------------- D. La guerra (26-33): trémolos, metales graves, bombo y coro oscuro
    D0 = 26
    ACD = ["Dm", "Eb", "Dm", "Eb", "Bb", "Gm", "Eb", "A"]
    GUERRA = ("D3:1.5 A3:.5 A3:2 | Bb3:1 A3:1 G3:1 Eb3:1 | D3:1.5 A3:.5 A3:2 | Bb3:2 C4:1 Bb3:1 |"
              "Bb3:1 A3:1 G3:1 F3:1 | G3:2 Bb3:1 D4:1 | Eb4:2 D4:1 C4:1 | C#4:3 E3:1")
    o.melodia("tbn", D0, GUERRA, 100, nivel=1.2, arco=False)
    o.melodia("cor", D0, GUERRA, 96, nivel=1.0, oct_=1, arco=False)
    for i, ac in enumerate(ACD):
        raiz, alto = voces(ac, 1, 60)
        crece = i / 7.0
        o.toca("tuba", D0 + i, 0, raiz + 12, 4, 92, nivel=1.0)
        o.toca("cb", D0 + i, 0, raiz + 12, 4, 96)
        o.toca("vc_tr", D0 + i, 0, raiz + 24, 4, 88)
        for m in alto:
            o.toca("vln_tr", D0 + i, 0, m + 12, 4, 70 + 30 * crece, (0.85, 1.1), nivel=0.75)
        # bombo y timbal: golpes de guerra
        golpes = [0, 2] if i < 6 else [0, 1, 2, 2.5, 3, 3.5]
        for g in golpes:
            o.toca("perc", D0 + i, g, 36, 1, 100 if g == 0 else 84, legato=False, nivel=1.4)
            o.toca("timp", D0 + i, g, (raiz + 24) if raiz + 24 <= 55 else raiz + 12, 0.5, 96 if g == 0 else 80, legato=False)
        # trompetas cortan en el contratiempo
        if i % 2 == 1:
            for m in alto:
                o.toca("tpt", D0 + i, 1.5, m + 12, 0.5, 96, nivel=0.7, legato=False, ataque=0.01, suelta=0.3)
    o.colchon(D0, ACD, lambda r, a: {}, 0, coro=64)
    o.toca("perc", D0 + 7, 0, 50, 4, 100, legato=False, nivel=1.5)
    o.toca("timp_r", D0 + 7, 0, nota("A2"), 4, 100, (0.5, 1.2))

    # ---------------- E. Clímax (34-41): el tema del principio con toda la orquesta y el coro
    E0 = 34
    ACE = ["Dm", "C", "Bb", "C", "Dm", "G", "Bb C", "D"]
    T1F = ("D5:1.5 E5:.5 F5:1 A5:1 | G5:1.5 F5:.5 E5:1 C5:1 | D5:2 F5:1 D5:1 | E5:3 C5:1 |"
           "D5:1.5 E5:.5 F5:1 A5:1 | B5:2 A5:1 G5:1 | F5:1 G5:1 E5:1 C5:1 | F#5:4")
    o.melodia("tpt", E0, T1F, 104, nivel=1.15, oct_=-1)
    o.melodia("cor", E0, T1F, 104, nivel=1.2, oct_=-1)
    o.melodia("vln", E0, T1F, 104, nivel=1.2)
    o.melodia("vln", E0, T1F, 96, nivel=0.8, oct_=1, sitio="vln2")
    o.melodia("fl", E0, T1F, 90, nivel=0.7, oct_=1)
    o.colchon(E0, ACE, lambda r, a: {"cb": [r], "vc": [r + 12], "vla": [a[0], a[2]], "tbn": [a[0] - 12, a[1] - 12]},
              92, 0.95, coro=88)
    for i, ac in enumerate(ACE):
        for k, x in enumerate(ac.split()):
            raiz, _ = voces(x, 1, 60)
            o.toca("tuba", E0 + i, k * 2, raiz + 12, 4 / len(ac.split()), 90, nivel=0.9)
            o.toca("timp", E0 + i, k * 2, (raiz + 24) if raiz + 24 <= 55 else raiz + 12, 1, 100, legato=False)
            o.toca("perc", E0 + i, k * 2, 36, 1, 96, legato=False, nivel=1.0)
    o.toca("perc", E0, 0, 49, 4, 110, legato=False, nivel=1.3)
    o.toca("perc", E0 + 4, 0, 49, 4, 100, legato=False, nivel=1.1)
    o.toca("perc", E0 + 7, 0, 49, 6, 120, legato=False, nivel=1.5)
    o.toca("timp_r", E0 + 6, 0, nota("A2"), 8, 90, (0.6, 1.3))
    # golpe final del clímax en re mayor que se sostiene
    for m in [nota("D2"), nota("D3"), nota("A3"), nota("F#4"), nota("D5")]:
        o.toca("vc" if m < 55 else "vla" if m < 64 else "vln", E0 + 8, 0, m, 4, 84, (1.0, 0.55))
    o.toca("cb", E0 + 8, 0, nota("D2"), 4, 84, (1.0, 0.55))
    for m in [nota("D4"), nota("F#4"), nota("A4")]:
        o.toca("cor", E0 + 8, 0, m, 3, 80, (1.0, 0.4), nivel=0.8)

    # ---------------- F. Epílogo (42-47): calma, la flauta recuerda el tema en mayor
    F0 = 42
    ACF = ["D", "G", "D", "Bm", "G", "D"]
    o.colchon(F0, ACF, cuerdas_suaves, 48, 0.8, coro=46)
    o.melodia("fl", F0, "D5:1.5 E5:.5 F#5:1 A5:1 | B5:2 A5:1 F#5:1 | G5:1.5 F#5:.5 E5:2 | D5:2 F#5:1 B4:1 | D5:4 | D5:4", 70, nivel=1.05)
    o.melodia("solo", F0 + 2, "r:4 | F#4:2 B4:2 | B4:4 | A4:4", 60, nivel=0.7)
    for k, n in enumerate("D3 A3 D4 F#4 A4 D5 F#5 A5".split()):
        o.toca("arpa", F0 + 5, k * 0.25, nota(n), 4, 60, legato=False, nivel=0.9)
    o.toca("glock", F0 + 5, 2, nota("D6"), 2, 50, legato=False, nivel=0.5)
    o.toca("timp_r", F0 + 4, 0, nota("D2"), 8, 36, (0.9, 0.2))
    return o


def coro_wav(o):
    """Coro con FluidR3 (Choir Aahs) en su propio wav."""
    import mido
    tpb = 480
    mid = mido.MidiFile(ticks_per_beat=tpb)
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage("set_tempo", tempo=1000000, time=0))  # 1 negra = 1 s
    tr.append(mido.Message("program_change", channel=0, program=52, time=0))
    tr.append(mido.Message("control_change", channel=0, control=91, value=40, time=0))
    ev = []
    for t, m, d, v in o.coro:
        ev.append((t, 1, m, v))
        ev.append((t + d, 0, m, v))
    ev.sort(key=lambda e: (e[0], e[1]))
    ahora = 0
    for t, on, m, v in ev:
        tick = int(t * tpb)
        tr.append(mido.Message("note_on" if on else "note_off", channel=0, note=m, velocity=int(v) if on else 0,
                               time=max(0, tick - ahora)))
        ahora = max(ahora, tick)
    mid.tracks.append(tr)
    ruta = os.path.join(TMP, "coro.mid")
    mid.save(ruta)
    wav = os.path.join(TMP, "coro.wav")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.5", "-r", "44100", "-F", wav, "-o", "synth.reverb.active=0",
                    "-o", "synth.chorus.active=1", SF2, ruta], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return oq._leer_wav(wav)


def main():
    os.makedirs(TMP, exist_ok=True)
    I = cargar()
    o = componer(I)
    coro = coro_wav(o)
    rms = np.sqrt((coro ** 2).mean()) + 1e-9
    o.mx.poner(coro * (0.05 / rms), 0.0, 0.0, 0.55, 1.0)
    audio = o.mx.sala(3.6)
    fin = int(170 * oq.SR)
    audio = audio[:fin]
    wav = os.path.join(TMP, "libro_epica.wav")
    oq.Mezcla.guardar_wav(audio, wav)
    filtros = ("highpass=f=28,acompressor=threshold=-20dB:ratio=2:attack=30:release=400,"
               "loudnorm=I=-18:TP=-1.5:LRA=14,areverse,afade=t=in:d=2,areverse")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", filtros, "-ar", "44100",
                    "-c:a", "libvorbis", "-q:a", "7", SALIDA], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SALIDA, "-c:a", "libmp3lame", "-q:a", "1",
                    os.path.join(TMP, "libro_epica.mp3")], check=True)
    print("escrito", SALIDA)


if __name__ == "__main__":
    main()
