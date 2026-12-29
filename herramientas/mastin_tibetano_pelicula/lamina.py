"""La lámina de las quince habilidades, con cuadros de lo filmado:  python3 lamina.py salida.jpg [cuadros.jpg: solo una tira para elegir los segundos] [--clase=berserker|chaman, que si no es la del Paladín]"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); V = '/tmp/peli/v'; W0, H0, F = 1280, 720, 30
NOCHE, TX, OR = (22, 28, 52), (236, 238, 246), (255, 206, 92)
def mo(t, w=600): f = ImageFont.truetype(RAIZ + '/juego/fuentes/Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
def cuadros(n, S):
    """Los cuadros de esos segundos, contados desde el cuadro magenta que marca el comienzo."""
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{V}/{n}.avi', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10**8); q = {int(round(s*F)): s for s in S}; vio = False; k = 0; o = {}
    while len(o) < len(q):
        b = p.stdout.read(W0*H0*3)
        if len(b) < W0*H0*3: break
        c = np.frombuffer(b, np.uint8).reshape(H0, W0, 3); m = c[::60, ::60].reshape(-1, 3).mean(0)
        if m[0] > 215 and m[1] < 45 and m[2] > 215: vio = True; continue
        if vio:
            if k in q: o[q[k]] = Image.fromarray(c.copy())
            k += 1
    p.stdout.close(); p.terminate(); p.wait(); return o
CLASE = next((a[8:] for a in sys.argv if a.startswith('--clase=')), 'paladin'); sys.argv = [a for a in sys.argv if not a.startswith('--')]
YO = next(r for r in json.load(open(RAIZ + '/juego/datos/habilidades.json'))['razas'] if r['id'] == {'paladin': 'mastin_tibetano', 'berserker': 'rottweiler', 'chaman': 'golden_retriever'}[CLASE])         # de qué raza son sus habilidades
# (habilidad, segundo o (escena, segundo), (dónde centrar x, y; qué parte del ancho se ve), qué hace)
L = [('m_escudo', [('portazo', .74, (.36, .52, .74), 'Lo empuja y lo deja mareado'), ('puerta_voladora', 2.60, (.50, .42, .80), 'Pega de ida y pega de vuelta'), ('echar_la_tranca', 4.72, (.52, .55, .72), 'Algunos golpes no entran'), ('aldabazo', 7.42, (.55, .55, .74), 'Al que le pega de cerca, se lo devuelve'), ('cinco_portazos', 11.24, (.36, .58, .76), 'Y el último lo bota')]),
     ('m_cruz', [('mazazo_en_cruz', .95, (.55, .50, .72), 'Dos golpes, y queda la cruz'), ('luz_del_farol', 2.62, (.42, .55, .76), 'Cura al que esté peor'), ('pisoton_de_luz', 4.80, (.50, .52, .84), 'Golpea y empuja a todos alrededor'), ('gran_cruz', 6.66, (.49, .60, .92), 'Cuatro golpes a los cuatro lados. Le cuesta vida'), ('cae_la_cumbre', 10.36, (.44, .48, .92), 'Lo sigue hasta que cae, y no hay defensa que valga')]),
     ('m_devocion', [('provocar', .72, (.50, .52, .80), 'Todos lo atacan a él'), ('cordada', 3.68, (.52, .52, .84), 'La mitad de lo que les peguen lo recibe él'), ('refugio', 6.42, (.50, .58, .74), 'Lo que viene de lejos pega menos'), ('sacrificio', 9.62, (.50, .55, .66), 'Da su vida para pegar más fuerte'), ('canto_de_la_montana', 13.90, (.50, .55, .92), 'Bendice a los suyos y maldice a los demás')])]
if CLASE == 'berserker':
    L = [('c_hachas', [('doble_hachazo', .65, (.55, .50, .72), 'Dos hachazos rápidos'), ('torbellino_de_hachas', 2.45, (.50, .56, .80), 'Gira y les pega tres veces a todos'), ('hachazo_de_lado', 4.25, (.60, .55, .78), 'Uno solo, ancho, para todos los de adelante'), ('hacha_voladora', 6.35, (.50, .48, .86), 'La lanza, pega fuerte y le vuelve a la mano'), ('ejecutar', 7.85, (.56, .54, .80), 'El doble, si al rival le queda poca vida')]),
         ('c_rabia', [('rabia', 1.25, (.52, .50, .84), 'Pega más fuerte, y también recibe más'), ('salto_furioso', 3.62, (.56, .52, .68), 'Le cae encima y lo derriba'), ('cabezazo', 5.45, (.58, .56, .74), 'Lo derriba y lo deja viendo estrellas'), ('pisoton_furioso', 7.25, (.50, .56, .84), 'Derriba a todos los de alrededor'), ('frenesi', 10.25, (.50, .52, .90), '10 segundos más rápido, y cada golpe lo cura')]),
         ('c_aguante', [('grunido', .95, (.42, .52, .84), 'Los que están cerca pegan menos'), ('segundo_aire', 3.65, (.50, .54, .76), 'Recupera un cuarto de su vida'), ('rugido_de_reto', 5.45, (.52, .60, .80), 'Todos lo atacan a él'), ('aguante_de_hierro', 8.45, (.54, .56, .80), 'Aguanta más, y se va curando'), ('imparable', 11.15, (.52, .56, .80), '6 segundos: nada lo frena ni lo derriba')])]
elif CLASE == 'chaman':
    L = [('c_vida', [('totem_de_vida', 2.75, (.52, .55, .84), 'Cura de a poco a los que estén cerca'), ('toque_sanador', 4.75, (.46, .56, .76), 'Lo junta un segundo, y cura a un amigo'), ('semilla_de_vida', 7.95, (.56, .54, .80), 'Cura a un amigo al instante'), ('circulo_ancestral', 11.15, (.50, .60, .84), 'Cura a todos los que estén adentro'), ('gran_espiritu', ('c_gran', 1.74), (.48, .50, .96), 'Levanta a los amigos caídos')]),
         ('c_agua', [('espiritu_del_rio', .67, (.42, .50, .76), 'Un pez de agua que pega y empuja'), ('lluvia_sanadora', 4.51, (.60, .56, .80), 'Cura a los suyos y frena a los demás'), ('ola', 7.80, (.58, .58, .80), 'Pega y empuja a los de adelante'), ('torrente', 9.70, (.45, .52, .86), 'Un chorro que los atraviesa a todos'), ('tormenta_del_espiritu', 11.87, (.50, .48, .90), 'Un remolino que pega, y cura a los suyos')]),
         ('c_bosque', [('raices_atrapantes', 1.40, (.48, .52, .80), 'Los amarra al suelo 2 segundos'), ('piel_de_roble', 4.55, (.55, .54, .72), 'Se cubre de corteza y aguanta más'), ('espinas_del_bosque', 6.50, (.50, .52, .80), 'Pegan, y los dejan más lentos'), ('furia_del_roble', 8.40, (.50, .42, .84), 'Los brazos de un roble derriban a todos'), ('bosque_vivo', 13.60, (.50, .56, .88), 'Los árboles pelean por él 6 segundos')])]
if __name__ == '__main__':
    W, M, S = 2400, 48, 20; w = (W - 2*M - 2*S)//3; h = round(w*.60); o = Image.new('RGB', (W, 9000), NOCHE); d = ImageDraw.Draw(o); y = M; tira = []
    f = mo(96, 900); d.text((W//2, y + 62), 'SUS QUINCE HABILIDADES', font=f, fill=OR, anchor='mm', stroke_width=6, stroke_fill=(10, 12, 28)); d.text((W//2, y + 150), 'Mastín tibetano, ' + {'paladin': 'Paladín', 'berserker': 'Berserker', 'chaman': 'Chamán'}[CLASE] + '. Filmado dentro del juego', font=mo(36, 600), fill=TX, anchor='mm'); y += 206
    for i, (n, H) in enumerate(L):
        r = YO['ramas'][i]; NOM = {q['id'].split('__')[1]: q['nombre'] for q in r['habilidades']}; P = {}; [P.setdefault(q[1][0] if isinstance(q[1], tuple) else n, []).append(q[1][1] if isinstance(q[1], tuple) else q[1]) for q in H]; C = {(m, t): c for m, S_ in P.items() for t, c in cuadros(m, S_).items()}; d.text((M + 4, y + 30), r['nombre'].upper(), font=mo(46, 900), fill=OR, anchor='lm'); y += 70
        for k, (id_, s, (cx, cy, pa), que) in enumerate(H):
            im = C[s if isinstance(s, tuple) else (n, s)]; tira.append(im.resize((480, 270), Image.LANCZOS)); fila = 0 if k < 3 else 1; col = k if k < 3 else k - 3; ww = w if k < 3 else (W - 2*M - S)//2; hh = h if k < 3 else round(ww*.52); x0 = M + col*(ww + S); y0 = y + fila*(h + S); a = W0*pa; b = a*hh/ww
            if b > H0: b = H0; a = b*ww/hh
            l = min(max(0, cx*W0 - a/2), W0 - a); t = min(max(0, cy*H0 - b/2), H0 - b); q = im.crop((round(l), round(t), round(l + a), round(t + b))).resize((ww, hh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
            g = np.array(q).astype(np.float32); al = np.clip((np.arange(hh) - hh + 150)/150, 0, 1)[:, None, None]**1.2*.86; q = Image.fromarray((g*(1 - al) + np.array(NOCHE)*al).astype(np.uint8)); ma = Image.new('L', (ww, hh), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, ww - 1, hh - 1), 18, fill=255); o.paste(q, (x0, y0), ma); d.rounded_rectangle((x0, y0, x0 + ww - 1, y0 + hh - 1), 18, outline=(196, 164, 104), width=2)
            d.text((x0 + 24, y0 + hh - 74), NOM[id_], font=mo(40, 800), fill=OR, anchor='lm'); d.text((x0 + 24, y0 + hh - 32), que, font=mo(27, 600), fill=TX, anchor='lm')
        y += h + S + round((W - 2*M - S)//2*.52) + 40
    o = o.crop((0, 0, W, y - 40 + M)); o.save(sys.argv[1], quality=90); print(o.size)
    if len(sys.argv) > 2: t = Image.new('RGB', (480*5, 270*3)); [t.paste(q, (480*(j % 5), 270*(j//5))) for j, q in enumerate(tira)]; t.save(sys.argv[2], quality=88)
