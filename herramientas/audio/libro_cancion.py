"""Música del libro de la intro: «Crónica de las Bestias».

Pieza original con aire celta y de cuento antiguo (arpa, guitarra de cuerdas de nylon,
flauta, cuerdas, coro y tambores graves en la parte de la guerra).
Se escribe en MIDI y se toca con FluidSynth y el banco de sonidos FluidR3_GM (licencia MIT).

Uso: python3 herramientas/audio/libro_cancion.py
Necesita: pip mido; apt fluidsynth fluid-soundfont-gm; ffmpeg.
Escribe juego/audio/musica/libro.ogg (y deja el .mid y el .wav en /tmp/libro_cancion).
"""
import os
import random
import subprocess

import mido

RAIZ = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
SALIDA = os.path.join(RAIZ, "juego", "audio", "musica", "libro.ogg")
TMP = "/tmp/libro_cancion"
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"

TPB = 480            # ticks por negra
BPM = 80
COMPAS = 3           # 3/4
rnd = random.Random(7)

NOTAS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def nota(n):
    """'C#5' -> número MIDI."""
    base = NOTAS[n[0]]
    i = 1
    while i < len(n) and n[i] in "#b":
        base += 1 if n[i] == "#" else -1
        i += 1
    return base + 12 * (int(n[i:]) + 1)


ACORDES = {
    "Dm": ["D", "F", "A"], "Bb": ["Bb", "D", "F"], "C": ["C", "E", "G"], "Am": ["A", "C", "E"],
    "F": ["F", "A", "C"], "Gm": ["G", "Bb", "D"], "A": ["A", "C#", "E"], "D": ["D", "F#", "A"],
    "Csus": ["C", "F", "G"], "Asus": ["A", "D", "E"],
}


def acorde(nombre, octava):
    """Notas del acorde en posición cerrada desde la fundamental en esa octava."""
    out = []
    prev = -1
    for n in ACORDES[nombre]:
        m = nota(n + str(octava))
        while m <= prev:
            m += 12
        out.append(m)
        prev = m
    return out


class Pista:
    def __init__(self, canal, programa, nombre, vol=100, pan=64, rev=92):
        self.rev = rev
        self.canal = canal
        self.programa = programa
        self.nombre = nombre
        self.ev = []           # (tick, tipo, nota, vel)
        self.vol = vol
        self.pan = pan

    def n(self, t, m, dur, vel, suelta=0.97):
        """t y dur en negras."""
        jit = rnd.uniform(-0.012, 0.012) if self.canal != 9 else rnd.uniform(-0.006, 0.006)
        a = max(0, int((t + jit) * TPB))
        b = max(a + 1, int((t + dur * suelta) * TPB))
        v = max(1, min(127, int(vel + rnd.uniform(-5, 5))))
        self.ev.append((a, 1, m, v))
        self.ev.append((b, 0, m, 0))

    def cc(self, t, num, val):
        self.ev.append((int(t * TPB), 2, num, val))

    def pista(self):
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage("track_name", name=self.nombre, time=0))
        if self.canal != 9:
            tr.append(mido.Message("program_change", channel=self.canal, program=self.programa, time=0))
        tr.append(mido.Message("control_change", channel=self.canal, control=7, value=self.vol, time=0))
        tr.append(mido.Message("control_change", channel=self.canal, control=10, value=self.pan, time=0))
        tr.append(mido.Message("control_change", channel=self.canal, control=91, value=self.rev, time=0))   # reverb
        tr.append(mido.Message("control_change", channel=self.canal, control=93, value=28, time=0))   # chorus
        ahora = 0
        for tk, tipo, a, b in sorted(self.ev, key=lambda e: (e[0], e[1])):
            dt = tk - ahora
            ahora = tk
            if tipo == 2:
                tr.append(mido.Message("control_change", channel=self.canal, control=a, value=b, time=dt))
            elif tipo == 1:
                tr.append(mido.Message("note_on", channel=self.canal, note=a, velocity=b, time=dt))
            else:
                tr.append(mido.Message("note_off", channel=self.canal, note=a, velocity=0, time=dt))
        return tr


def melodia(s):
    """'A4:1.5 G4:.5 r:1' -> [(inicio, midi|None, dur)]."""
    out, t = [], 0.0
    for tok in s.split():
        n, d = tok.split(":")
        d = float(d)
        out.append((t, None if n == "r" else nota(n), d))
        t += d
    return out


# ------------------------------------------------------------------ partitura

INTRO = ["Dm", "Bb", "C", "Am", "Dm", "Bb", "Gm", "Asus A"]
A = ["Dm", "C", "Bb", "C", "Dm", "F", "C", "A",
     "Bb", "C", "Dm", "Bb", "Gm", "A", "Dm", "Dm"]
B = ["Bb", "F", "C", "Dm", "Bb", "F", "Gm", "A",
     "Bb", "C", "Am", "Dm", "Gm", "C", "F", "A"]
FINAL = ["Bb", "C", "Gm", "Asus A", "D", "D"]

MEL_A = """
A4:1.5 G4:.5 F4:1 | E4:1 G4:1 C5:1 | D5:2 C5:.5 Bb4:.5 | G4:2 A4:1 |
F4:1.5 E4:.5 D4:1 | A4:1 C5:1 F5:1 | E5:2 D5:.5 C5:.5 | C#5:3 |
D5:1.5 F5:.5 D5:1 | C5:1 E5:1 G5:1 | F5:1.5 E5:.5 D5:1 | D5:2 Bb4:1 |
G4:1 Bb4:1 D5:1 | C#5:1.5 B4:.5 A4:1 | D5:3 | r:3
"""

MEL_B = """
D4:1 D4:.5 F4:.5 Bb4:1 | A4:2 C5:1 | G4:1 E4:1 C4:1 | D4:3 |
D4:1 F4:.5 G4:.5 Bb4:1 | C5:2 A4:1 | Bb4:1 A4:1 G4:1 | A4:3 |
F5:1.5 D5:.5 Bb4:1 | E5:1.5 C5:.5 G4:1 | A4:1 C5:1 E5:1 | D5:3 |
D5:1 Bb4:1 G4:1 | C5:1 E5:1 G5:1 | F5:1.5 E5:.5 C5:1 | E5:2 C#5:1
"""

MEL_FINAL = "D5:1.5 C5:.5 Bb4:1 | C5:1 E5:1 G5:1 | Bb4:1 D5:1 G5:1 | E5:2 C#5:1 | F#5:3 | D5:3"

MEL_INTRO = "r:3 | r:3 | r:3 | r:3 | A5:1.5 G5:.5 F5:1 | D5:3 | Bb4:1 D5:1 G5:1 | E5:2 C#5:1"


def limpia(s):
    return s.replace("|", " ").split()


def compases(lista):
    """['Dm', 'Asus A'] -> [(acorde, inicio_en_compás, largo)]"""
    out = []
    for c in lista:
        p = c.split()
        out.append([(x, i * COMPAS / len(p), COMPAS / len(p)) for i, x in enumerate(p)])
    return out


def main():
    os.makedirs(TMP, exist_ok=True)
    arpa = Pista(0, 46, "Arpa", 104, 44)
    guit = Pista(1, 24, "Guitarra", 92, 84)
    flauta = Pista(2, 73, "Flauta", 108, 60)
    cuerdas = Pista(3, 48, "Cuerdas", 84, 64)
    bajo = Pista(4, 42, "Chelo", 96, 70)
    coro = Pista(5, 52, "Coro", 78, 56)
    trompa = Pista(6, 60, "Trompa", 88, 72)
    celesta = Pista(7, 8, "Celesta", 82, 50)
    timbal = Pista(8, 47, "Timbal", 100, 64)
    tambor = Pista(9, 0, "Tambores", 104, 64)
    violin = Pista(10, 40, "Violín", 96, 76)
    pistas = [arpa, guit, flauta, cuerdas, bajo, coro, trompa, celesta, timbal, tambor, violin]

    t = 0.0      # en negras

    def arpegio(ac, ini, largo, octava, vel, p=arpa, sube=True):
        notas = acorde(ac, octava)
        patron = [notas[0], notas[1] + 12 if len(notas) > 1 else notas[0], notas[2], notas[0] + 12,
                  notas[2] + 12 if sube else notas[1], notas[1] + 12]
        paso = 0.5
        k = 0
        x = 0.0
        while x < largo - 1e-6:
            p.n(ini + x, patron[k % len(patron)], 0.9, vel - (0 if k % 3 == 0 else 10), suelta=1.6)
            x += paso
            k += 1

    def colchon(p, ac, ini, largo, octava, vel):
        for m in acorde(ac, octava):
            p.n(ini, m, largo, vel, suelta=1.0)

    def tocar_mel(p, texto, ini, vel, oct_extra=0):
        for x, m, d in melodia(" ".join(limpia(texto))):
            if m is not None:
                p.n(ini + x, m + 12 * oct_extra, d, vel + (6 if d >= 1.5 else 0), suelta=0.94)

    # --- intro: el libro cerrado, la vela; celesta y arpa en lo agudo
    for i, c in enumerate(compases(INTRO)):
        for ac, x, l in c:
            arpegio(ac, t + i * 3 + x, l, 4, 66 + i * 2)
            colchon(cuerdas, ac, t + i * 3 + x, l, 3, 42 + i * 3)
            bajo.n(t + i * 3 + x, acorde(ac, 2)[0], l, 58)
    tocar_mel(celesta, MEL_INTRO, t, 70)
    t += len(INTRO) * 3

    # --- A: el tema en la flauta sobre arpa y guitarra
    def seccion_a(ini, fuerte):
        for i, c in enumerate(compases(A)):
            for ac, x, l in c:
                arpegio(ac, ini + i * 3 + x, l, 3, 74 + fuerte * 8)
                # guitarra: bajo y dos golpes
                g = acorde(ac, 3)
                guit.n(ini + i * 3 + x, g[0] - 12, 1, 62 + fuerte * 6)
                for b in (1, 2):
                    for m in g:
                        guit.n(ini + i * 3 + x + b, m, 0.9, 50 + fuerte * 6)
                colchon(cuerdas, ac, ini + i * 3 + x, l, 3, 50 + fuerte * 22)
                bajo.n(ini + i * 3 + x, acorde(ac, 2)[0], l, 66 + fuerte * 14)
                if fuerte:
                    colchon(coro, ac, ini + i * 3 + x, l, 4, 64)
                    timbal.n(ini + i * 3 + x, acorde(ac, 2)[0] if acorde(ac, 2)[0] >= 40 else acorde(ac, 2)[0] + 12, 1, 86)
                    tambor.n(ini + i * 3 + x, 41, 0.5, 92)
                    tambor.n(ini + i * 3 + x + 2, 45, 0.5, 64)
                    tambor.n(ini + i * 3 + x + 2.5, 45, 0.5, 70)
        tocar_mel(flauta, MEL_A, ini, 92 + fuerte * 10)
        if fuerte:
            tocar_mel(violin, MEL_A, ini, 84)
            tocar_mel(trompa, MEL_A, ini, 70, oct_extra=-1)

    seccion_a(t, 0)
    t += len(A) * 3

    # --- B: la guerra; cuerdas, trompa y tambores graves
    for i, c in enumerate(compases(B)):
        for ac, x, l in c:
            ini = t + i * 3 + x
            colchon(cuerdas, ac, ini, l, 3, 74 + (i // 4) * 6)
            # cuerdas graves en corcheas repetidas (pulso de marcha)
            raiz = acorde(ac, 2)[0]
            for k in range(6):
                bajo.n(ini + k * 0.5, raiz, 0.45, 70 + (14 if k == 0 else 0) + (i // 4) * 4, suelta=0.8)
            timbal.n(ini, raiz if raiz >= 40 else raiz + 12, 1, 84 + (i // 4) * 6)
            tambor.n(ini, 41, 0.5, 100)
            tambor.n(ini + 1, 45, 0.5, 66)
            tambor.n(ini + 1.5, 45, 0.5, 72)
            tambor.n(ini + 2, 41, 0.5, 84)
            if i >= 8:
                colchon(coro, ac, ini, l, 4, 58 + (i - 8) * 3)
                arpegio(ac, ini, l, 4, 62)
    tocar_mel(trompa, MEL_B, t, 92)
    tocar_mel(violin, MEL_B, t + 24, 80)     # el violín se suma en la segunda mitad
    t += len(B) * 3

    # --- A': el tema completo, con coro y tambores
    seccion_a(t, 1)
    t += len(A) * 3

    # --- final: se calma y cierra en re mayor (esperanza)
    for i, c in enumerate(compases(FINAL)):
        for ac, x, l in c:
            ini = t + i * 3 + x
            arpegio(ac, ini, l, 3, 72 - i * 4)
            colchon(cuerdas, ac, ini, l, 3, 66 - i * 6)
            colchon(coro, ac, ini, l, 4, 56 - i * 5)
            bajo.n(ini, acorde(ac, 2)[0], l, 70 - i * 4)
    tocar_mel(flauta, MEL_FINAL, t, 90)
    t += len(FINAL) * 3
    # acorde final largo
    for m in acorde("D", 3) + [nota("D5"), nota("F#5")]:
        arpa.n(t, m, 6, 70, suelta=1.0)
    colchon(cuerdas, "D", t, 6, 3, 50)
    bajo.n(t, nota("D2"), 6, 60)
    celesta.n(t + 0.5, nota("A6"), 3, 58)
    celesta.n(t + 1.0, nota("D7"), 4, 52)
    t += 7

    mid = mido.MidiFile(ticks_per_beat=TPB)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
    meta.append(mido.MetaMessage("time_signature", numerator=3, denominator=4, time=0))
    mid.tracks.append(meta)
    for p in pistas:
        mid.tracks.append(p.pista())
    ruta_mid = os.path.join(TMP, "libro.mid")
    mid.save(ruta_mid)
    print("duración: %.1f s" % (t * 60 / BPM))

    wav = os.path.join(TMP, "libro.wav")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "44100", "-F", wav,
                    "-o", "synth.reverb.room-size=0.82", "-o", "synth.reverb.width=0.9",
                    "-o", "synth.reverb.level=0.6", SF2, ruta_mid],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # sonoridad pareja, un poco de aire y un fundido muy corto al final
    filtros = ("highpass=f=35,acompressor=threshold=-20dB:ratio=2.2:attack=30:release=400,"
               "loudnorm=I=-18:TP=-1.5:LRA=11,areverse,afade=t=in:d=1.5,areverse")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", filtros,
                    "-ar", "44100", "-c:a", "libvorbis", "-q:a", "6", SALIDA], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SALIDA, "-c:a", "libmp3lame", "-q:a", "2",
                    os.path.join(TMP, "libro.mp3")], check=True)
    print("escrito", SALIDA)


if __name__ == "__main__":
    main()
