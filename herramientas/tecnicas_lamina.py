"""La tabla de ataques del Sapo Ninja, el Lince Comando y el Halcón Piloto en imagen, una por monstruo, con una foto de cada ataque en el juego.

    python3 herramientas/tecnicas_lamina.py fotos              saca las fotos (Godot: antes, graba_godot.py copia)
    python3 herramientas/tecnicas_lamina.py arma carpeta       deja tabla_<monstruo>.png en la carpeta
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); RAIZ = os.path.dirname(AQUI)
from ataques_monstruos import efecto, co
MONT = os.path.join(RAIZ, 'juego/fuentes/Montserrat.ttf')
def letra(t, peso=600): f = ImageFont.truetype(MONT, t); f.set_variation_by_axes([peso]); return f
FOTOS = '/tmp/tecnicas_fotos'; J = json.load(open(os.path.join(RAIZ, 'juego/datos/ataques_monstruos.json'), encoding='utf-8'))
# ataque: segundos después del primer golpe en que se ve mejor
CUANDO = dict(combo=.95, cadera=.55, tacle=.75, llave=.9, rodillazos=.35, barrida=.25, salto=.06, furia=1.7, defensa=.25, kunai=.12, invocacion=.12, corte_fantasma=.6, clones=.05, lenguetazo=.12, bumeran=.0, rueda=.05, torbellino=.2, niebla=.35, rizo=.3, agarra=.40, rafaga=.05, picada=.04, desde_el_sol=.05, rasante=.04, tirabuzon=.05, vendaval=.5, barrera=3.8, eyeccion=.35, cortina=.25, teledirigida=.05, emboscada=.05, sustitucion=.04)
CAM = dict(agarra=(8, 8.6), barrera=(12, 9.0), invocacion=(12, 9.0), kunai=(10, 7.2), salto=(10, 7.0), caida=(10, 7.0), picada=(10, 7.0), desde_el_sol=(10, 7.0), eyeccion=(8, 7.6), rizo=(8, 6.6), rafaga=(12, 7.6), bumeran=(10, 7.2), teledirigida=(10, 7.4), vendaval=(10, 7.0), tacle=(10, 6.0))
COLOR = {'eleva': (150, 215, 255), 'agarra': (255, 170, 90), 'aturde': (255, 224, 102), 'derriba': (255, 224, 102), 'empuja': (255, 179, 71), 'trae': (255, 179, 71), 'frena': (143, 216, 255), 'ciega': (215, 215, 230), 'debilita': (190, 195, 215), 'marca': (255, 110, 110), 'envenena': (150, 225, 90)}

def fotos():
    os.makedirs(FOTOS, exist_ok=True); P = []
    for i, M in J.items():
        T = []
        for k, a in M['ataques'].items():
            t1 = a['aviso'] if 'contra' not in a else 1.0; al, d = CAM.get(k, (9, 5.2)); T.append(f"{k}:{t1 + CUANDO.get(k, .06):.2f}:-64:{al}:{d*.92:.1f}")
        P.append(subprocess.Popen([sys.executable, os.path.join(AQUI, 'graba_godot.py'), 'fotos', 'pruebas/tecnicas.tscn', '640x400', 'FOTOS=' + FOTOS, 'MUNDO=1', 'QUIEN=' + i, 'TOMAS=' + ','.join(T)], stdout=subprocess.DEVNULL))
    [p.wait() for p in P]

def partir(d, t, f, ancho):
    L = ['']
    for w in t.split():
        if d.textlength((L[-1] + ' ' + w).strip(), font=f) > ancho: L.append(w)
        else: L[-1] = (L[-1] + ' ' + w).strip()
    return L

def arma(i, sal):
    M = J[i]; f = M['ficha']; W, FW, FH, M_ = 1500, 300, 188, 36; AL = FH + 22; n = len(M['ataques']); ap = M['aparte']; H = 210 + n*AL + (60 + 44*len(ap) if ap else 0) + 40
    im = Image.new('RGB', (W, H), (24, 20, 30)); d = ImageDraw.Draw(im); d.text((M_, 30), M['nombre'], font=letra(68, 800), fill=(255, 226, 160)); d.text((M_, 116), f"Nivel {f['nivel']}, {f['rango']} · vida {f['vida']} · ataque {f['ataque']} · {n} ataques con efecto", font=letra(29, 600), fill=(225, 220, 235))
    d.text((M_, 160), 'Daño: veces su ataque si pega todo. Son números propuestos.', font=letra(23, 500), fill=(165, 158, 180)); y = 210
    for k, a in M['ataques'].items():
        d.rounded_rectangle((M_ - 12, y, W - M_ + 12, y + AL - 12), 16, fill=(38, 33, 47)); g = [x for x in os.listdir(FOTOS) if x.startswith(f'{i}_{k}_')]
        if g:
            p = Image.open(os.path.join(FOTOS, g[0])); w, h = p.size; p = p.crop((int(w*.12), int(h*.06), int(w*.88), int(h*.06) + int(w*.76*(FH - 10)/FW))).resize((FW, FH - 10), Image.LANCZOS); m = Image.new('L', p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, FW - 1, FH - 11), 12, fill=255); im.paste(p, (M_, y + 10), m)
        x = M_ + FW + 26; d.text((x, y + 10), a['nombre'], font=letra(35, 750), fill=(255, 255, 255)); q = d.textlength(a['nombre'], font=letra(35, 750))
        if a['vida'] < 1: d.text((x + q + 16, y + 21), f"con menos de {co(a['vida']*100)}% de vida", font=letra(21, 600), fill=(255, 130, 130))
        d.text((x, y + 56), f"Daño {co(a['total'])} · llega a {co(a['hasta'])} bloques · " + ('contesta si le pegas' if 'contra' in a else 'responde a un golpe fuerte' if 'reaccion' in a else f"avisa {co(a['aviso'])} s") + f" · cada {co(a['espera'])} s", font=letra(23, 550), fill=(190, 183, 205))
        e = efecto(a); L = partir(d, e[0].upper() + e[1:] + '.', letra(26, 700), W - M_ - x - 6); c = next((v for q_, v in COLOR.items() if 'te ' + q_ in e), (235, 230, 240)); yy = y + 91
        for l in L[:2]: d.text((x, yy), l, font=letra(26, 700), fill=c); yy += 32
        for l in partir(d, a['esquiva'], letra(23, 500), W - M_ - x - 6)[:2]: d.text((x, yy + 3), l, font=letra(23, 500), fill=(225, 222, 232)); yy += 28
        y += AL
    if ap:
        y += 8; d.text((M_, y), 'Quedan como gesto, sin daño', font=letra(28, 750), fill=(255, 226, 160)); y += 44
        for k, v in ap.items(): d.text((M_, y), f"{k.replace('_', ' ')}: {v[0].lower() + v[1:].replace('Gesto. ', '')}" if not v.startswith(('Gesto', 'Entrada')) else f"{k.replace('_', ' ')}: {v.split('. ', 1)[1][0].lower() + v.split('. ', 1)[1][1:]}", font=letra(23, 500), fill=(210, 205, 220)); y += 40
    os.makedirs(sal, exist_ok=True); im.save(os.path.join(sal, f'tabla_{i}.png')); return im.size

if __name__ == '__main__':
    if sys.argv[1] == 'fotos': fotos()
    else: print([arma(i, sys.argv[2]) for i in J])
