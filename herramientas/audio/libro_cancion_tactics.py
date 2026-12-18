"""Segunda música del libro: «Crónica de las Bestias — Marcha de los Tres Siglos».

Pieza original con aire de orquesta de táctica medieval: marcha en do menor con
redoblante militar, cuerdas en ostinato, clave, maderas, metales y coro en el clímax.
Usa las ayudas de libro_cancion.py (MIDI con mido, FluidSynth + FluidR3_GM, licencia MIT).

Uso: python3 herramientas/audio/libro_cancion_tactics.py
Escribe juego/audio/musica/libro_tactics.ogg (y el .mid/.wav/.mp3 en /tmp/libro_cancion).
"""
import os
import subprocess

import mido

from libro_cancion import ACORDES, SF2, TMP, TPB, Pista, acorde, melodia, limpia, nota

RAIZ = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
SALIDA = os.path.join(RAIZ, "juego", "audio", "musica", "libro_tactics.ogg")
BPM = 92
COMPAS = 4

ACORDES.update({
    "Cm": ["C", "Eb", "G"], "Ab": ["Ab", "C", "Eb"], "G": ["G", "B", "D"], "Eb": ["Eb", "G", "Bb"],
    "Fm": ["F", "Ab", "C"], "Gm": ["G", "Bb", "D"], "Bb": ["Bb", "D", "F"], "Cmay": ["C", "E", "G"],
})

INTRO = ["Cm", "Cm", "Ab", "Bb", "Cm", "Ab", "Fm G", "G"]
A = ["Cm", "Bb", "Ab", "G", "Cm", "Eb Bb", "Fm", "G",
     "Ab", "Eb", "Fm", "Cm", "Ab", "Bb", "Fm G", "Cm"]
B = ["Eb", "Bb", "Cm", "Gm", "Ab", "Eb", "Fm", "G"]
FINAL = ["Ab", "Bb", "G", "Cmay"]

MEL_A = """
C5:1.5 D5:.5 Eb5:1 G5:1 | F5:1.5 Eb5:.5 D5:2 | Eb5:1 C5:1 Ab4:.75 Bb4:.25 C5:1 | B4:3 G4:1 |
C5:1.5 D5:.5 Eb5:1 G5:1 | Bb5:1.5 Ab5:.5 G5:1 F5:1 | Ab5:1.5 G5:.5 F5:1 Eb5:1 | D5:3 r:1 |
Eb5:1.5 F5:.5 G5:1 Ab5:1 | G5:2 Bb4:1 Eb5:1 | F5:1.5 G5:.5 Ab5:1 C6:1 | G5:3 Eb5:1 |
C6:1.5 Bb5:.5 Ab5:1 G5:1 | F5:1.5 Eb5:.5 D5:1 Bb4:1 | C5:1 F5:1 D5:1 B4:1 | C5:4
"""
MEL_B = """
G5:2 F5:1 Eb5:1 | D5:3 F5:1 | Eb5:2 D5:1 C5:1 | D5:4 |
C5:2 Eb5:1 Ab5:1 | G5:2 Bb4:2 | C5:1 Eb5:1 Ab5:1 F5:1 | G5:2 D5:1 B4:1
"""
LLAMADA = """
r:4 | r:4 | C4:.75 C4:.25 Eb4:1 Ab4:2 | G4:.75 F4:.25 D4:3 |
C4:.75 C4:.25 Eb4:1 G4:2 | C5:2 Ab4:2 | F4:1 Ab4:1 D4:1 B3:1 | D4:4
"""
MEL_FINAL = "C5:2 Eb5:2 | D5:2 F5:2 | G5:2 B4:1 D5:1 | C5:4"


def compases(lista):
    out = []
    for c in lista:
        p = c.split()
        out.append([(x, i * COMPAS / len(p), COMPAS / len(p)) for i, x in enumerate(p)])
    return out


def main():
    os.makedirs(TMP, exist_ok=True)
    vln = Pista(0, 48, "Cuerdas", 92, 58, rev=70)
    bajo = Pista(1, 43, "Contrabajo", 104, 70, rev=60)
    oboe = Pista(2, 68, "Oboe", 100, 52, rev=74)
    clar = Pista(3, 71, "Clarinete", 86, 60, rev=74)
    trompa = Pista(4, 60, "Trompas", 96, 74, rev=80)
    tpt = Pista(5, 56, "Trompetas", 92, 66, rev=78)
    tbn = Pista(6, 57, "Trombones", 84, 80, rev=72)
    tuba = Pista(7, 58, "Tuba", 86, 64, rev=60)
    clave = Pista(8, 6, "Clave", 76, 40, rev=60)
    perc = Pista(9, 0, "Redoblante", 98, 64, rev=58)
    timbal = Pista(10, 47, "Timbales", 104, 64, rev=70)
    coro = Pista(11, 52, "Coro", 80, 56, rev=96)
    flauta = Pista(12, 73, "Flauta", 92, 50, rev=82)
    arpa = Pista(13, 46, "Arpa", 88, 40, rev=86)
    fagot = Pista(14, 70, "Fagot", 84, 76, rev=70)
    pistas = [vln, bajo, oboe, clar, trompa, tpt, tbn, tuba, clave, perc, timbal, coro, flauta, arpa, fagot]

    SNARE, CRASH, BOMBO = 38, 49, 36

    def tocar_mel(p, texto, ini, vel, oct_extra=0):
        for x, m, d in melodia(" ".join(limpia(texto))):
            if m is not None:
                p.n(ini + x, m + 12 * oct_extra, d, vel + (6 if d >= 1.5 else 0), suelta=0.92)

    def colchon(p, ac, ini, largo, octava, vel):
        for m in acorde(ac, octava):
            p.n(ini, m, largo, vel, suelta=1.0)

    def ostinato(ac, ini, largo, vel, oct_=4):
        """Corcheas cortas de cuerdas: fundamental, quinta, octava, quinta."""
        a = acorde(ac, oct_)
        patron = [a[0], a[2], a[0] + 12, a[2], a[1], a[2], a[0] + 12, a[2]]
        k = 0
        x = 0.0
        while x < largo - 1e-6:
            vln.n(ini + x, patron[k % 8], 0.5, vel + (10 if k % 4 == 0 else 0), suelta=0.55)
            x += 0.5
            k += 1

    def marcha_bajo(ac, ini, largo, vel):
        a = acorde(ac, 2)
        notas = [a[0], a[0], a[2] - 12 if a[2] - 12 >= 28 else a[2], a[0]]
        for k in range(int(largo)):
            bajo.n(ini + k, notas[k % 4], 1, vel + (8 if k == 0 else 0), suelta=0.7)

    def redoble(ini, vel=80):
        """Un compás de marcha militar."""
        for x, v in [(0, 1.0), (1, 0.6), (1.5, 0.55), (1.75, 0.6), (2, 0.85), (3, 0.6), (3.5, 0.55), (3.75, 0.7)]:
            perc.n(ini + x, SNARE, 0.2, int(vel * v))

    def rulo(ini, largo, v0, v1):
        pasos = int(largo / 0.125)
        for k in range(pasos):
            perc.n(ini + k * 0.125, SNARE, 0.1, int(v0 + (v1 - v0) * k / max(1, pasos - 1)))

    t = 0.0

    # --- intro: cuerdas graves en trémolo, llamada de trompas y redoble que crece
    for i, c in enumerate(compases(INTRO)):
        for ac, x, l in c:
            ini = t + i * 4 + x
            colchon(vln, ac, ini, l, 3, 48 + i * 5)
            bajo.n(ini, acorde(ac, 2)[0], l, 70 + i * 3, suelta=1.0)
            tuba.n(ini, acorde(ac, 1)[0] + 12, l, 46 + i * 4, suelta=1.0)
            if i >= 4:
                colchon(tbn, ac, ini, l, 3, 52 + (i - 4) * 6)
    tocar_mel(trompa, LLAMADA, t, 86)
    timbal.n(t, nota("C3"), 2, 90)
    timbal.n(t + 8, nota("Ab2"), 2, 84)
    rulo(t + 16, 16, 30, 96)
    for k in range(4):
        timbal.n(t + 28 + k, nota("G2"), 1, 70 + k * 8)
    t += len(INTRO) * 4

    # --- A: la marcha; maderas con el tema, cuerdas en ostinato y clave
    def seccion_a(ini, tutti):
        for i, c in enumerate(compases(A)):
            for ac, x, l in c:
                s = ini + i * 4 + x
                ostinato(ac, s, l, 64 + tutti * 12)
                marcha_bajo(ac, s, l, 74 + tutti * 10)
                for k in range(int(l)):
                    if k % 2 == 0:
                        for m in acorde(ac, 4):
                            clave.n(s + k, m, 0.9, 54)
                if tutti:
                    colchon(tbn, ac, s, l, 3, 72)
                    colchon(coro, ac, s, l, 4, 66)
                    tuba.n(s, acorde(ac, 1)[0] + 12, l, 76, suelta=0.95)
                    raiz = acorde(ac, 2)[0]
                    timbal.n(s, raiz if raiz >= 40 else raiz + 12, 1, 92)
                    if l >= 4:
                        timbal.n(s + 2, raiz if raiz >= 40 else raiz + 12, 1, 74)
                else:
                    fagot.n(s, acorde(ac, 2)[0] + 12, l, 64, suelta=0.9)
            redoble(ini + i * 4, 74 + tutti * 18)
            perc.n(ini + i * 4, BOMBO, 0.5, 70 + tutti * 20)
        if tutti:
            perc.n(ini, CRASH, 2, 100)
            tocar_mel(tpt, MEL_A, ini, 94)
            tocar_mel(vln, MEL_A, ini, 70)
            tocar_mel(trompa, MEL_A, ini, 80, oct_extra=-1)
        else:
            barras = [b.strip() for b in MEL_A.replace("\n", " ").split("|") if b.strip()]
            mitad1 = " | ".join(barras[:8])
            mitad2 = " | ".join(barras[8:])
            tocar_mel(oboe, mitad1, ini, 92)
            tocar_mel(clar, mitad1, ini, 78, oct_extra=-1)
            tocar_mel(trompa, mitad2, ini + 32, 92, oct_extra=-1)
            tocar_mel(oboe, mitad2, ini + 32, 74)

    seccion_a(t, 0)
    t += len(A) * 4

    # --- B: respiro; flauta, arpa y clave, sin redoblante
    for i, c in enumerate(compases(B)):
        for ac, x, l in c:
            s = t + i * 4 + x
            colchon(vln, ac, s, l, 3, 58)
            bajo.n(s, acorde(ac, 2)[0], l, 64, suelta=1.0)
            a = acorde(ac, 4)
            for k in range(int(l * 2)):
                clave.n(s + k * 0.5, [a[0], a[1], a[2], a[1]][k % 4], 0.5, 50, suelta=0.9)
            a3 = acorde(ac, 3)
            for k in range(int(l)):
                arpa.n(s + k, [a3[0], a3[2], a3[0] + 12, a3[1] + 12][k % 4], 1.5, 62, suelta=1.4)
    tocar_mel(flauta, MEL_B, t, 90)
    tocar_mel(clar, MEL_B, t + 16, 70, oct_extra=-1)
    rulo(t + 28, 4, 30, 92)
    t += len(B) * 4

    # --- A': todo junto, con trompetas, coro y timbales
    seccion_a(t, 1)
    t += len(A) * 4

    # --- final: cadencia de fanfarria que se abre a do mayor
    for i, c in enumerate(compases(FINAL)):
        for ac, x, l in c:
            s = t + i * 4 + x
            colchon(vln, ac, s, l, 3, 82)
            colchon(tbn, ac, s, l, 3, 80)
            colchon(coro, ac, s, l, 4, 74)
            bajo.n(s, acorde(ac, 2)[0], l, 90, suelta=1.0)
            tuba.n(s, acorde(ac, 1)[0] + 12, l, 82, suelta=1.0)
            raiz = acorde(ac, 2)[0]
            timbal.n(s, raiz if raiz >= 40 else raiz + 12, 1, 96)
            if i < 3:
                redoble(s, 90)
    tocar_mel(tpt, MEL_FINAL, t, 100)
    tocar_mel(trompa, MEL_FINAL, t, 86, oct_extra=-1)
    rulo(t + 12, 4, 60, 110)
    t += len(FINAL) * 4
    # golpe final
    for p, oc, v in [(vln, 3, 96), (tbn, 3, 92), (coro, 4, 84), (tpt, 4, 98), (trompa, 3, 90)]:
        colchon(p, "Cmay", t, 4, oc, v)
    bajo.n(t, nota("C2"), 4, 100, suelta=1.0)
    tuba.n(t, nota("C2"), 4, 90, suelta=1.0)
    timbal.n(t, nota("C3"), 2, 112)
    perc.n(t, CRASH, 4, 110)
    perc.n(t, BOMBO, 1, 110)
    t += 6

    mid = mido.MidiFile(ticks_per_beat=TPB)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
    meta.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    mid.tracks.append(meta)
    for p in pistas:
        mid.tracks.append(p.pista())
    ruta_mid = os.path.join(TMP, "libro_tactics.mid")
    mid.save(ruta_mid)
    print("duración: %.1f s" % (t * 60 / BPM))

    wav = os.path.join(TMP, "libro_tactics.wav")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.5", "-r", "44100", "-F", wav,
                    "-o", "synth.reverb.room-size=0.78", "-o", "synth.reverb.width=1.0",
                    "-o", "synth.reverb.level=0.55", SF2, ruta_mid],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    filtros = ("highpass=f=30,acompressor=threshold=-18dB:ratio=2.5:attack=20:release=300,"
               "loudnorm=I=-17:TP=-1.5:LRA=12,areverse,afade=t=in:d=1.2,areverse")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", filtros,
                    "-ar", "44100", "-c:a", "libvorbis", "-q:a", "6", SALIDA], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SALIDA, "-c:a", "libmp3lame", "-q:a", "2",
                    os.path.join(TMP, "libro_tactics.mp3")], check=True)
    print("escrito", SALIDA)


if __name__ == "__main__":
    main()
