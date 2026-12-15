"""Vista previa de la pose ociosa (juego3d/jugador/pose_ociosa.gd) sin abrir Godot.

Uso:  python3 herramientas/pose_ociosa_vista.py [raza ...]       -> referencias/pose_ociosa/<raza>.gif y lámina .png

Hace lo mismo que pose_ociosa.gd: carga el cuadro quieto (cuerpo + equipo + cara), reparte los triángulos en piezas
rígidas con las mismas reglas, y las gira con los mismos ángulos. Dibuja con herramientas/rasterizar.c (se compila
solo). Si cambian los ángulos en pose_ociosa.gd hay que cambiarlos acá también (POSES).
"""
import json, math, os, struct, subprocess, sys
import numpy as np
from scipy.spatial.transform import Rotation as Rr
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
SALIDA = os.path.join(RAIZ, "referencias", "pose_ociosa")
BIN = "/tmp/rasterizar_ocio"
V = 1.0 / 24.0
ORDEN = ["cuerpo", "pierna_i", "pierna_d", "pie_i", "pie_d", "planta_i", "planta_d", "cabeza", "brazo_i", "brazo_d",
         "antebrazo_i", "antebrazo_d", "cola"]
PADRE = {"cuerpo": "", "pierna_i": "", "pierna_d": "", "pie_i": "pierna_i", "pie_d": "pierna_d", "planta_i": "pie_i",
         "planta_d": "pie_d", "cabeza": "cuerpo", "brazo_i": "cuerpo", "brazo_d": "cuerpo", "antebrazo_i": "brazo_i",
         "antebrazo_d": "brazo_d", "cola": "cuerpo"}
CODO, RODILLA, TOBILLO = 16, 5, 2
EQUIPO = {"casco": "superior", "armadura": "superior", "pantalones": "superior", "zapatos": "superior"}


def leer_glb(ruta):
    b = open(ruta, "rb").read()
    jl = struct.unpack("<I", b[12:16])[0]
    js = json.loads(b[20:20 + jl])
    bl = struct.unpack("<I", b[20 + jl:24 + jl])[0]
    datos = b[28 + jl:28 + jl + bl]

    def acc(i):
        a = js["accessors"][i]; bv = js["bufferViews"][a["bufferView"]]
        dt = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        arr = np.frombuffer(datos[off:off + a["count"] * n * np.dtype(dt).itemsize], dt)
        arr = arr.reshape(a["count"], n) if n > 1 else arr
        if a.get("normalized") and dt != np.float32:
            arr = arr.astype(np.float32) / np.iinfo(dt).max
        return arr
    out = []
    for nd in js["nodes"]:
        if "mesh" not in nd:
            continue
        for pr in js["meshes"][nd["mesh"]]["primitives"]:
            P = acc(pr["attributes"]["POSITION"]).astype(float)
            C = np.array(acc(pr["attributes"]["COLOR_0"]), float) if "COLOR_0" in pr["attributes"] else np.ones((len(P), 4))
            if C.max() > 1.5:
                C = C / 255.0
            I = acc(pr["indices"]).astype(int) if "indices" in pr else np.arange(len(P))
            if "scale" in nd:
                P = P * np.array(nd["scale"])
            if "translation" in nd:
                P = P + np.array(nd["translation"])
            out.append((P, C[:, :3], I.reshape(-1, 3), nd.get("name", "")))
    return out


class Pose:
    def __init__(self, raza):
        self.gato = raza.startswith("gato")
        self.ancho = 8.5 if raza.startswith("perro_mastin_tibetano") else (8.0 if raza.startswith("perro_rottweiler") else 7.5)
        a = self.ancho
        self.piv = {"cuerpo": (0, 11, 0), "pierna_i": (-(a - 3.5), 11, 0), "pierna_d": (a - 3.5, 11, 0),
                    "pie_i": (-(a - 3.5), RODILLA, 0), "pie_d": (a - 3.5, RODILLA, 0), "planta_i": (-(a - 3.5), TOBILLO, 0),
                    "planta_d": (a - 3.5, TOBILLO, 0), "cabeza": (0, 24, 0), "brazo_i": (-(a + 2.5), 21.5, 0),
                    "brazo_d": (a + 2.5, 21.5, 0), "antebrazo_i": (-(a + 2.5), CODO, 0), "antebrazo_d": (a + 2.5, CODO, 0),
                    "cola": (0, 11, -4)}
        # los mismos archivos que carga pose_ociosa.gd: las piezas de herramientas/exportar_ocio.py y la cara entera
        macho = raza.replace("_hembra", "")
        rutas = [f"{RAIZ}/arte3d/personajes/{raza}/cuerpo_ocio.glb"]
        for s_, r in EQUIPO.items():
            rutas.append(f"{RAIZ}/arte3d/equipo/{raza if s_ == 'casco' else macho}/{s_}_{r}_ocio.glb")
        self.partes = {}
        for ru in rutas:
            for P, C, I, nombre in leer_glb(ru):
                Vv = P / V
                self.partes.setdefault(nombre, []).extend((Vv[i], C[i[0]]) for i in I)
        for ru in (f"{RAIZ}/arte3d/caras/{raza}/ojos_0.glb", f"{RAIZ}/arte3d/caras/{raza}/boca_0.glb"):
            if os.path.exists(ru):
                for P, C, I, _n in leer_glb(ru):
                    self.partes.setdefault("cabeza", []).extend((P[i] / V, C[i[0]]) for i in I)
        self.largo = 21.5 - min(v[:, 1].min() for v, _ in self.partes["brazo_d"] + self.partes.get("antebrazo_d", []))
        self.a4 = math.acos(max(-0.3, min(0.6, (self.largo - 11) / 10.5)))
        # sentado como gato: el trasero en el suelo (cadera a ~3,5 vóxeles), los pies de atrás planos un poco adelante y
        # las patas de adelante rectas al suelo: el torso se inclina lo justo para que lleguen
        self.ts = math.acos(max(math.cos(0.96), min(math.cos(0.26), (self.largo - 3.5) / 10.5)))
        self.ab = 0.0
        self.lado = 1.0
        self.dur = 4.0

    def corta(self, lo, hi):
        """¿La caja del triángulo cruza algún límite entre piezas? (entonces se parte en celdas de 1 vóxel)"""
        a = self.ancho
        for k, planos in ((0, (a, -a, a + 1, -a - 1, 3.6, -3.6)), (1, (7, 11, 24, 25, 26, 28)), (2, (-4.6,))):
            for q in planos:
                if lo[k] < q - 1e-4 and hi[k] > q + 1e-4:
                    return True
        return False

    def trozos(self, t):
        """Los triángulos del mallado juntan caras de muchos vóxeles: los que cruzan de una pieza a otra se cortan en
        celdas de 1 vóxel (como pose_ociosa.gd). Devuelve [(triángulo, centro del vóxel dueño)]."""
        n = np.cross(t[1] - t[0], t[2] - t[0])
        ln = np.linalg.norm(n)
        if ln < 1e-9:
            return []
        n = n / ln
        lo, hi = t.min(0), t.max(0)
        if not self.corta(lo, hi):
            return [(t, t.mean(0) - n * 0.5)]
        k = int(np.argmax(np.abs(n)))
        u, w = [i for i in range(3) if i != k]
        out = []
        # baricéntricas en el plano (u, w)
        x0, y0 = t[0][u], t[0][w]; x1, y1 = t[1][u], t[1][w]; x2, y2 = t[2][u], t[2][w]
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        # las esquinas de los vóxeles caen en los vértices: la grilla parte de la esquina del triángulo
        for ii in range(int(round(hi[u] - lo[u]))):
            for jj in range(int(round(hi[w] - lo[w]))):
                i, j = lo[u] + ii, lo[w] + jj
                cx, cy = i + 0.5, j + 0.5
                b0 = ((y1 - y2) * (cx - x2) + (x2 - x1) * (cy - y2)) / d
                b1 = ((y2 - y0) * (cx - x2) + (x0 - x2) * (cy - y2)) / d
                if b0 < -1e-6 or b1 < -1e-6 or 1 - b0 - b1 < -1e-6:
                    continue
                def p(a_, b_):
                    q = np.zeros(3); q[k] = t[0][k]; q[u] = a_; q[w] = b_; return q
                q00, q10, q11, q01 = p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)
                if np.dot(np.cross(q10 - q00, q11 - q00), n) < 0:
                    q10, q01 = q01, q10
                cen = p(cx, cy) - n * 0.5
                out.append((np.array([q00, q10, q11]), cen))
                out.append((np.array([q00, q11, q01]), cen))
        return out

    def parte(self, c):
        X, Y, Z = c
        if Z < -4.6 and abs(X) < 3.6 and Y < 26:
            return "cola"
        if Y >= 7 and ((abs(X) >= self.ancho and Y < 25) or (abs(X) >= self.ancho + 1 and Y < 28)):
            return "brazo_d" if X > 0 else "brazo_i"
        if Y >= 24:
            return "cabeza"
        if Y < 11:
            return "pierna_d" if X > 0 else "pierna_i"
        return "cuerpo"

    # ---- las mismas poses que pose_ociosa.gd
    @staticmethod
    def e(x, y, z):
        return Rr.from_euler("YXZ", [y, x, z])

    @staticmethod
    def apuntar(d):
        d = np.array(d, float); d /= np.linalg.norm(d)
        a = np.array([0, -1.0, 0]); ax = np.cross(a, d); s = np.linalg.norm(ax)
        return Rr.from_rotvec(ax / s * math.atan2(s, a @ d)) if s > 1e-6 else Rr.identity()

    def dedos(self, r, pierna, d):
        """la punta del pie (eje +z de la planta) hacia d, sin importar el muslo y la pierna (como _dedos del juego)."""
        s_ = pierna[-2:]
        gp = r.get(pierna, Rr.identity()) * r.get("pie" + s_, Rr.identity())
        d = np.array(d, float); d /= np.linalg.norm(d); a = np.array([0, 0, 1.0])
        ax = np.cross(a, d); sn = np.linalg.norm(ax)
        q = Rr.from_rotvec(ax / sn * math.atan2(sn, a @ d)) if sn > 1e-6 else Rr.identity()
        r["planta" + s_] = gp.inv() * q

    MUSLO = -1.82                                   # el muslo hacia adelante y un poco arriba; el pie vuelve a quedar vertical

    def sentado(self, r, t):
        ts = self.ts; e = self.e
        r.update(cuerpo=e(ts, 0, 0), cabeza=e(-ts, 0.22 * math.sin(t * 0.55), 0), brazo_i=e(-ts - self.ab, 0, 0),
                 brazo_d=e(-ts - self.ab, 0, 0), pierna_i=e(self.MUSLO, 0, 0.1), pierna_d=e(self.MUSLO, 0, -0.1),
                 pie_i=e(self.MUSLO, 0, 0.1).inv(), pie_d=e(self.MUSLO, 0, -0.1).inv(),
                 cola=e(-1.2, 0.25 * math.sin(t * 1.1) if self.gato else 0.5 * math.sin(t * 9.0), 0))

    def cuatro(self, r, t):
        e = self.e; a4 = self.a4
        r.update(cuerpo=e(a4, 0, 0), cabeza=e(-a4, 0.2 * math.sin(t * 0.6), 0), brazo_i=e(-a4, 0, 0), brazo_d=e(-a4, 0, 0),
                 pierna_i=Rr.identity(), pierna_d=Rr.identity(),
                 cola=e(-0.6, 0.2 * math.sin(t * 1.2) if self.gato else 0.55 * math.sin(t * 10.0), 0))

    def pose(self, que, t):
        e = self.e; L = self.lado; ts = self.ts; a4 = self.a4; ab = self.ab
        brazo = "brazo_d" if L > 0 else "brazo_i"; otro = "brazo_i" if L > 0 else "brazo_d"
        pierna = "pierna_d" if L > 0 else "pierna_i"; pie = "pie_d" if L > 0 else "pie_i"
        hombro = np.array([L * (self.ancho + 2.5), 10.5, 0.0])
        r = {}
        if que == "de_pie":
            return {}
        if que == "sentado":
            self.sentado(r, t)
        elif que == "cuatro":
            self.cuatro(r, t)
        elif que == "lamer_pata":
            self.sentado(r, t); l = max(0.0, math.sin(t * 8.5))
            cab = (-ts + 0.45 + 0.12 * l, 0.45 * L, -0.12 * L); r["cabeza"] = e(*cab)
            boca = np.array([0, 13, 0]) + e(*cab).apply([0, 3.0, 7.5])
            r[brazo] = self.apuntar(boca + np.array([1.5 * L, -1.0 + 0.6 * l, 0.5]) - hombro)
        elif que == "lavar_cara":
            self.sentado(r, t); ciclo = (t % 1.6) / 1.6; lamer = ciclo < 0.45
            barrido = np.clip((ciclo - 0.45) / 0.5, 0, 1); barrido = barrido * barrido * (3 - 2 * barrido)
            l = max(0.0, math.sin(t * 9.0)) if lamer else 0.0
            cab = (-ts + (0.45 + 0.12 * l if lamer else 0.15), (0.45 if lamer else 0.2) * L, (-0.12 if lamer else -0.3) * L)
            r["cabeza"] = e(*cab)
            boca = np.array([0, 13, 0]) + e(*cab).apply([0, 3.0, 7.5]) + np.array([1.5 * L, -1.0, 0.5])
            oreja = np.array([0, 13, 0]) + e(*cab).apply([5.5 * L, 11.0, 3.0])
            r[brazo] = self.apuntar((boca if lamer else boca + (oreja - boca) * barrido) - hombro)
        elif que == "lamer_pierna":
            self.sentado(r, t); l = max(0.0, math.sin(t * 8.0))
            r.update(cuerpo=e(0.15, 0, 0), cabeza=e(0.6 + 0.1 * l, 0.45 * L, 0))
            r[pierna] = e(-2.6, 0, 0.5 * L); r[pie] = e(0.5, 0, 0); r[otro] = e(-0.4, 0, 0); r[brazo] = e(-0.75, 0, 0.2 * L)
            self.dedos(r, pierna, (0.1 * L, 1.0, 0.35))
        elif que == "estirarse":
            self.cuatro(r, t)
            s0 = np.clip(t / 0.9, 0, 1); s1 = np.clip((t - (self.dur - 0.8)) / 0.8, 0, 1)
            k = (s0 * s0 * (3 - 2 * s0)) * (1 - s1 * s1 * (3 - 2 * s1))
            r.update(cuerpo=e(a4 + 0.35 * k, 0, 0), brazo_i=e(-a4 - 1.4 * k, 0, 0), brazo_d=e(-a4 - 1.4 * k, 0, 0),
                     cabeza=e(-a4 - 0.7 * k, 0, 0), cola=e(-0.6 - 1.0 * k, 0.15 * math.sin(t * 2.0), 0),
                     pierna_i=e(0.12 * k, 0, 0), pierna_d=e(0.12 * k, 0, 0))
        elif que == "rascar_oreja":
            self.sentado(r, t); ra = math.sin(t * 28.0)
            r.update(cuerpo=e(ts, 0, -0.22 * L), cabeza=e(-ts + 0.25, 0.15 * L, 0.65 * L + 0.04 * ra), cola=e(-1.2, 0.35 * math.sin(t * 7.0), 0))
            r[pierna] = e(-1.55, 0, (1.25 + 0.12 * ra) * L); r[pie] = e(0.6, 0, 0); r[brazo] = e(-ts - ab, 0, 0.25 * L)
            self.dedos(r, pierna, (0.25 * L, 1.0, 0.45))
        elif que == "olfatear":
            self.cuatro(r, t)
            r.update(cabeza=e(-a4 + 0.45 + 0.05 * math.sin(t * 15.0) * max(0.0, math.sin(t * 2.3)), 0.4 * math.sin(t * 1.3), 0),
                     cola=e(-0.9, 0.5 * math.sin(t * 11.0), 0))
        elif que == "sacudirse":
            self.cuatro(r, t); f = math.sin(math.pi * min(1, max(0, t / max(0.2, self.dur - 0.2))))
            r.update(cuerpo=e(a4, 0, 0.32 * math.sin(t * 30 - 0.6) * f), cabeza=e(-a4, 0.35 * math.sin(t * 30) * f, 0.25 * math.sin(t * 30 - 0.3) * f),
                     cola=e(-0.6, 0.7 * math.sin(t * 30 - 1.4) * f, 0))
        elif que == "perseguir_cola":
            self.cuatro(r, t); p = math.sin(t * 16.0)
            r.update(cuerpo=e(a4, 0.25 * L, 0), cabeza=e(-a4 + 0.1, 1.0 * L, 0), cola=e(-0.4, 0.9 * L + 0.2 * math.sin(t * 12), 0),
                     pierna_i=e(0.4 * p, 0, 0), pierna_d=e(-0.4 * p, 0, 0), brazo_i=e(-a4 - 0.4 * p, 0, 0), brazo_d=e(-a4 + 0.4 * p, 0, 0))
        return r

    def triangulos(self, rot, giro=0.0, desplazar=(0, 0)):
        G = {}

        def glob(n):
            if n in G:
                return G[n]
            R = rot.get(n, Rr.identity()); p = np.array(self.piv[n], float); padre = PADRE[n]
            if padre == "":
                G[n] = (R, p)
            else:
                Rp, pp = glob(padre); G[n] = (Rp * R, pp + Rp.apply(p - np.array(self.piv[padre], float)))
            return G[n]
        out = []
        for n, lst in self.partes.items():
            R, P = glob(n); pv = np.array(self.piv[n], float)
            for v, c in lst:
                out.append((R.apply(v - pv) + P, c))
        ymin = min(v[:, 1].min() for v, _ in out)
        Rg = Rr.from_euler("y", giro)
        d = np.array([desplazar[0], -ymin, desplazar[1]])
        return [(Rg.apply(v + d), c) for v, c in out]


def compilar():
    if not os.path.exists(BIN):
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-o", BIN, os.path.join(AQUI, "rasterizar.c"), "-lm"], check=True)


def dibujar(tris, W=360, H=330, yaw=-0.75, pitch=0.42, esc=6.0):
    buf = bytearray()
    for v, c in tris:
        buf += np.asarray(v, np.float32).tobytes() + bytes([int(c[0] * 255), int(c[1] * 255), int(c[2] * 255), 0])
    open("/tmp/ocio_t.bin", "wb").write(buf)
    subprocess.run([BIN, "/tmp/ocio_t.bin", "/tmp/ocio_t.ppm", str(W), str(H), str(yaw), str(pitch), str(esc)], check=True)
    return Image.open("/tmp/ocio_t.ppm").convert("RGB")


def guion(gato):
    # (pose, duración, lado)
    if gato:
        return [("de_pie", 0.6, 1), ("sentado", 1.4, 1), ("lamer_pata", 3.0, 1), ("sentado", 1.0, 1), ("lavar_cara", 3.2, -1),
                ("sentado", 0.8, 1), ("lamer_pierna", 3.0, 1), ("sentado", 0.8, 1), ("estirarse", 3.2, 1), ("sentado", 1.0, 1)]
    return [("de_pie", 0.6, 1), ("sentado", 1.4, 1), ("rascar_oreja", 2.6, 1), ("sentado", 0.8, 1), ("olfatear", 2.4, 1),
            ("sacudirse", 1.5, 1), ("sentado", 0.8, 1), ("perseguir_cola", 2.8, 1), ("cuatro", 1.0, 1), ("sentado", 1.0, 1)]


def animacion(raza, fps=15):
    p = Pose(raza)
    cuadros = []
    antes = {n: Rr.identity() for n in ORDEN}
    giro = 0.0
    for que, dur, lado in guion(p.gato):
        p.lado = lado; p.dur = dur
        desde = dict(antes)
        n = int(dur * fps)
        for k in range(n):
            t = k / fps
            meta = p.pose(que, t)
            f = min(1.0, t / 0.55); f = f * f * (3 - 2 * f)
            rot = {}
            for nn in ORDEN:
                a = desde.get(nn, Rr.identity()); b = meta.get(nn, Rr.identity())
                rot[nn] = Rr.from_quat(_slerp(a.as_quat(), b.as_quat(), f))
            antes = rot
            if que == "perseguir_cola":
                giro += (1 / fps) * 2 * math.pi / 0.95 * -lado * min(1.0, t / 0.6)
            else:
                giro *= 0.7
            im = dibujar(p.triangulos(rot, giro))
            ImageDraw.Draw(im).text((10, 310), que.replace("_", " "), fill=(70, 50, 40))
            cuadros.append(im)
    return cuadros


def _slerp(a, b, f):
    if np.dot(a, b) < 0:
        b = -b
    d = np.clip(np.dot(a, b), -1, 1)
    if d > 0.9995:
        q = a + f * (b - a)
        return q / np.linalg.norm(q)
    th = math.acos(d)
    return (math.sin((1 - f) * th) * a + math.sin(f * th) * b) / math.sin(th)


def main():
    compilar()
    os.makedirs(SALIDA, exist_ok=True)
    razas = sys.argv[1:] or ["gato_maine_coon", "perro_beagle"]
    for raza in razas:
        cuadros = animacion(raza)
        ruta = os.path.join(SALIDA, raza + ".gif")
        cuadros[0].save(ruta, save_all=True, append_images=cuadros[1:], duration=66, loop=0)
        print(ruta, len(cuadros), "cuadros")


if __name__ == "__main__":
    main()
