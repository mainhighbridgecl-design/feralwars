"""Vista previa de las animaciones por piezas de los monstruos de hielo (cuerpo_hielo.gd), sin abrir Godot.
python3 herramientas/hielo_animaciones_vista.py  ->  referencias/monstruos/hielo_animaciones.png
Los giros de cada pose copian a mano los valores de juego3d/combate/cuerpo_hielo.gd: si se cambian allá, cambiarlos aquí."""
import sys, os, math, importlib.util, io, contextlib
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("mh3", "herramientas/monstruos_hielo_3d.py")
mh3 = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(mh3)
vx = mh3.mh.je.vx
from PIL import Image, ImageDraw, ImageFont

def R(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]); Ry = np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); Rz = np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Ry @ Rx @ Rz

def posar(mid, nombre, giros):
    vox, de, piv = mh3.modelo_de(nombre)
    padres = mh3.PADRES.get(mid, {})
    alto = max(k[1] for k in vox) + 1
    mundo = {}
    def tr(n):
        if n in mundo: return mundo[n]
        p = np.array(piv.get(n, (0, 0, 0)), float)
        g = giros.get(n, {})
        rot = R(*g.get("r", (0, 0, 0)))
        off = np.array(g.get("o", (0, 0, 0)), float) * alto
        madre = padres.get(n)
        if madre and madre in set(de.values()):
            Mm, tm = tr(madre)
        else:
            Mm, tm = np.eye(3), np.zeros(3)
        # punto x -> Mm @ (p + off + rot @ (x - p)) + tm   (madre ya es mundo)
        M = Mm @ rot
        t = Mm @ (p + off - rot @ p) + tm
        mundo[n] = (M, t)
        return mundo[n]
    out = {}
    subs = np.array([(a, b, c) for a in (0.25, 0.75) for b in (0.25, 0.75) for c in (0.25, 0.75)])
    for (x, y, z), col in vox.items():
        M, t = tr(de[(x, y, z)])
        pts = (np.array([x, y, z]) + subs) @ M.T + t
        for q in np.floor(pts).astype(int):
            out[tuple(q)] = col
    return out

class Mo: pass
def foto(v, k=1):
    m = Mo(); m.v = mh3.mitad(v, k) if k > 1 else v
    im = vx.render(m)
    f = 0.5 * k
    return im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.LANCZOS if k == 1 else Image.NEAREST)

def pata_giro(d, alza, paso):
    d = np.array([d[0], 0, d[1]]); d = d / (np.linalg.norm(d) or 1)
    eje = np.cross(d, [0, 1, 0]); eje = eje / np.linalg.norm(eje)
    adel = -np.sign(d[0]) if abs(d[0]) > 0.01 else 1
    def rod(ax, a):
        ax = np.array(ax, float); K = np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])
        return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
    B = rod(eje, alza) @ rod([0, 1, 0], paso * adel)
    # a euler YXZ
    rx = math.asin(-max(-1, min(1, B[1, 2])))
    ry = math.atan2(B[0, 2], B[2, 2]); rz = math.atan2(B[1, 0], B[1, 1])
    return (rx, ry, rz)
def patas(mid, nombre, fn):
    vox, de, piv = mh3.modelo_de(nombre)
    g = {}
    for lado in "id":
        for i in range(4):
            n = "pata_%s%d" % (lado, i)
            pts = np.array([k for k, p in de.items() if p == n], float)
            d = (pts[:, 0].mean() - piv[n][0], pts[:, 2].mean() - piv[n][2])
            alza, paso = fn(lado, i)
            g[n] = {"r": pata_giro(d, alza, paso)}
    return g
def tripode(lado, i, f=math.pi / 4):
    grupo = (i + (0 if lado == "i" else 1)) % 2
    ff = f + (math.pi if grupo else 0)
    return max(0, math.sin(ff)) * 0.35, math.cos(ff) * 0.28
P = {
 "errante_glacial": {
   "paso": {"pierna_i": {"r": (-0.45,0,0)}, "pierna_d": {"r": (0.45,0,0)}, "brazo_i": {"r": (0.35,0,0)}, "brazo_d": {"r": (-0.35,0,0)}, "torso": {"r": (0.08,0.08,0.06)}},
   "espera: mira su mano": {"brazo_d": {"r": (-1.3,0.3,0.2)}, "cabeza": {"r": (0.45,0.35,0)}},
   "carga": {"brazo_i": {"r": (-2.8,0,0.35)}, "brazo_d": {"r": (-2.8,0,-0.35)}, "torso": {"r": (-0.22,0,0)}, "cabeza": {"r": (-0.2,0,0)}},
   "golpe": {"brazo_i": {"r": (-1.1,0,0)}, "brazo_d": {"r": (-1.1,0,0)}, "torso": {"r": (0.4,0,0)}, "cabeza": {"r": (0.2,0,0)}}},
 "golem_glaciar": {
   "paso": {"pierna_i": {"r": (-0.38,0,0)}, "pierna_d": {"r": (0.38,0,0)}, "brazo_i": {"r": (0.3,0,0)}, "brazo_d": {"r": (0.12,0,0)}, "torso": {"r": (0.05,0,0.09)}},
   "espera: golpe al pecho": {"brazo_i": {"r": (-1.4,0.4,0.6)}, "torso": {"r": (-0.1,0,0)}},
   "carga": {"brazo_d": {"r": (1.2,0,0.45)}, "torso": {"r": (-0.1,-0.4,0)}, "brazo_i": {"r": (-0.3,0,0)}},
   "golpe": {"brazo_d": {"r": (-1.6,0,0)}, "torso": {"r": (0.3,0.3,0)}}},
 "vigia_sin_rostro": {
   "paso": {"pierna_i": {"r": (-0.3,0,0)}, "pierna_d": {"r": (0.3,0,0)}, "brazo_i": {"r": (0.25,0,0)}, "brazo_d": {"r": (0.05,0,0)}, "torso": {"r": (0.1,0.05,0.05)}},
   "espera: ladea la cabeza": {"cabeza": {"r": (0.1,0,0.65)}},
   "carga": {"brazo_d": {"r": (-0.5,0,1.3)}, "torso": {"r": (0,-0.5,0)}, "cabeza": {"r": (0,-0.3,0)}},
   "golpe": {"brazo_d": {"r": (-1.2,0,-0.5)}, "torso": {"r": (0.1,0.6,0)}, "cabeza": {"r": (0,0.3,0)}},
   "lamento": {"cabeza": {"r": (-0.9,0,0)}, "torso": {"r": (-0.3,0,0)}, "brazo_i": {"r": (-0.3,0,-0.55)}, "brazo_d": {"r": (-0.3,0,0.55)}}},
 "espectro_helado": {
   "paso": {"cuerpo": {"r": (0.15,0,0)}, "faldon": {"r": (0.3,0,0)}, "manto": {"r": (0.08,0,0)}, "brazo_i": {"r": (0.25,0,0)}, "brazo_d": {"r": (0.2,0,0)}, "farol": {"r": (0.35,0,0)}},
   "espera: alza el farol": {"brazo_d": {"r": (-1.0,-0.3,0)}, "farol": {"r": (1.0,0,0)}, "cabeza": {"r": (0.35,0.35,0)}},
   "carga": {"brazo_i": {"r": (-2.4,0.2,-0.5)}, "cuerpo": {"r": (-0.12,0.25,0)}},
   "golpe": {"brazo_i": {"r": (-0.6,0,0.9)}, "cuerpo": {"r": (0.2,-0.35,0)}, "cabeza": {"r": (0.2,0,0)}}},
 "carambalo": {
   "paso": dict({"nucleo": {"r": (0.25,0,0)}}, **{n: {"r": (0.35,0,0)} for n in ["caramb%d" % i for i in range(9)] + ["caramb_c"]}),
   "carga": dict({"nucleo": {"o": (0,0.08,-0.12)}}, **{n: {"r": (0.35,0,0)} for n in ["caramb%d" % i for i in range(9)] + ["caramb_c"]}),
   "golpe": dict({"nucleo": {"o": (0,0,0.3)}}, **{n: {"r": (-1.3,0,0)} for n in ["caramb%d" % i for i in range(9)] + ["caramb_c"]})},
}
P["cristaracnido"] = {
   "paso": patas("cristaracnido", "Cristarácnido", tripode),
   "espera: amenaza": dict(patas("cristaracnido", "Cristarácnido", lambda l, i: (1.0 if i == 0 else 0, 0)), cuerpo={"r": (-0.3,0,0), "o": (0,0.06,0)}),
   "carga": dict(patas("cristaracnido", "Cristarácnido", lambda l, i: (1.13 if i == 0 else -0.07, 0)), cuerpo={"r": (-0.35,0,0), "o": (0,0.05,-0.04)}),
   "golpe": dict(patas("cristaracnido", "Cristarácnido", lambda l, i: (-0.25 if i == 0 else 0, 0.35 if i == 0 else 0)), cuerpo={"r": (0.25,0,0), "o": (0,0,0.1)})}
P["cristalito"] = {"paso": patas("cristalito", "Cristalito", tripode),
   "golpe": {"cuerpo": {"r": (-0.1,0,0), "o": (0,0.1,0.35)}}}
nombres = dict((i, n) for i, n, *_ in mh3.HIELO)
filas = []
for mid, poses in P.items():
    k = mh3.GRUESO.get(mid, 1)
    fila = [("quieto", foto(posar(mid, nombres[mid], {}), k))]
    for pn, g in poses.items():
        fila.append((pn, foto(posar(mid, nombres[mid], g), k)))
    filas.append((nombres[mid], fila))
    print("ok", mid)
fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
H = [max(i.height for _, i in f) for _, f in filas]
W = max(sum(i.width + 30 for _, i in f) for _, f in filas) + 200
hoja = Image.new("RGB", (W, sum(H) + 50 * len(filas) + 20), (24, 30, 44))
d = ImageDraw.Draw(hoja); y = 20
for (nombre, fila), h in zip(filas, H):
    d.text((12, y + h // 2), nombre, fill=(200, 235, 255), font=fnt)
    x = 200
    for pn, im in fila:
        hoja.paste(im, (x, y + h - im.height), im)
        d.text((x, y + h + 6), pn, fill=(130, 170, 210), font=fnt)
        x += im.width + 30
    y += h + 50
hoja.save("referencias/monstruos/hielo_animaciones.png")

print(hoja.size)
