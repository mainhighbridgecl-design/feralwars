"""Las láminas del Golden Retriever adentro del juego, con cuadros de lo filmado (filma.sh deja los .avi en /tmp/peli/v).
    python3 lamina.py chaman salida.jpg [tira.jpg]      sus quince habilidades
    python3 lamina.py clases salida.jpg [tira.jpg]      las del Guardián y las del Rastreador
    python3 lamina.py gestos salida.jpg [tira.jpg]      lo que siente y lo que hace solo
tira.jpg: los cuadros enteros, para elegir los segundos."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); V = '/tmp/peli/v'; W0, H0, F = 1280, 720, 30
FONDO, TX, OR = (20, 44, 42), (240, 240, 230), (255, 200, 92)
def mo(t, w=600): f = ImageFont.truetype(RAIZ + '/juego/fuentes/Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
def cuadros(n, S):
    """Los cuadros de esos segundos, contados desde el cuadro magenta que marca el comienzo."""
    p = subprocess.Popen(['ffmpeg', '-v', 'fatal', '-i', f'{V}/{n}.avi', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10**8); q = {int(round(s*F)): s for s in S}; vio = False; k = 0; o = {}
    while len(o) < len(q):
        b = p.stdout.read(W0*H0*3)
        if len(b) < W0*H0*3: break
        c = np.frombuffer(b, np.uint8).reshape(H0, W0, 3); m = c[::60, ::60].reshape(-1, 3).mean(0)
        if m[0] > 215 and m[1] < 45 and m[2] > 215: vio = True; continue
        if vio:
            if k in q: o[q[k]] = Image.fromarray(c.copy())
            k += 1
    p.stdout.close(); p.terminate(); p.wait(); return o
D = {r['id']: r for r in json.load(open(RAIZ + '/juego/datos/habilidades.json'))['razas']}
def nombre(casa, h): return next(q['nombre'] for r in D[casa]['ramas'] for q in r['habilidades'] if q['id'].endswith('__' + h))
def parte(n, h):
    """En qué segundo se lanza esa habilidad, según el guion."""
    return next(c[0] for c in json.load(open(f'/tmp/peli/e/{n}.json'))['cosas'] if c[1] == 'hab' and c[2] == h)
# (qué, segundos desde que se lanza, (centro x, centro y, qué parte del ancho se ve), qué hace)
CH = [('Tótem', 'golden_retriever', 'g_totem', [('toque_sanador', .62, (.5, .5, .8), 'Pone la patita, y cura'), ('semilla_de_vida', 1.25, (.5, .45, .8), 'Le brota una flor en la cabeza'), ('totem_de_vida', 1.0, (.5, .55, .8), 'Su bastón, en grande'), ('circulo_ancestral', 1.05, (.5, .55, .9), 'Limpia lo malo y protege'), ('gran_espiritu', 1.35, (.5, .45, .9), 'Todos los que cuidaron antes que él')]),
      ('Espíritus', 'golden_retriever', 'g_rio', [('espiritu_del_rio', .36, (.45, .42, .72), 'Un pez viejo sale del río'), ('lluvia_sanadora', 1.5, (.47, .56, .80), 'La nube tiene cara de perro'), ('ola', .62, (.55, .55, .85), 'Los moja y los empuja'), ('torrente', .50, (.55, .5, .95), 'Atraviesa a toda la fila'), ('tormenta_del_espiritu', .72, (.55, .5, .95), 'Levanta el agua entera')]),
      ('Naturaleza', 'golden_retriever', 'g_bosque', [('raices_atrapantes', .80, (.55, .55, .85), 'No los sueltan'), ('piel_de_roble', .85, (.5, .5, .8), 'Le duele menos'), ('espinas_del_bosque', .62, (.55, .55, .85), 'Zarzas bajo los pies'), ('furia_del_roble', .72, (.5, .5, .9), 'Una pata de roble baja del cielo'), ('bosque_vivo', 1.45, (.55, .5, .95), 'Arbolitos que pelean')])]
CL = [('Guardián, el salvavidas', 'pastor_aleman', 'g_guardian', [('estocada', .28, (.5, .5, .85), 'Con todo el largo de la lanza'), ('barrido', .40, (.5, .55, .85), 'Todos para atrás'), ('lanza_arrojadiza', .32, (.5, .5, .95), 'Y vuelve a su mano'), ('embate_de_escudo', .34, (.5, .55, .85), 'Con la tabla de surf'), ('muro_de_escudos', .9, (.5, .5, .85), 'Nadie pasa'), ('silbato', .38, (.5, .5, .85), '¡Afuera del agua!'), ('persecucion', .40, (.5, .5, .85), '¡Voy!'), ('esposas', .85, (.5, .55, .85), 'Rescatado, quiera o no'), ('fortin', 1.6, (.5, .45, .9), 'Aquí se está bien')]),
      ('Rastreador, el perro de caza', 'beagle', 'g_rastreador', [('virote_certero', .26, (.5, .5, .85), 'Con la escopeta'), ('rafaga', .52, (.5, .5, .85), 'Cuatro seguidos'), ('disparo_de_caceria', .55, (.5, .5, .9), 'Se asusta de lo que hizo, y le encanta'), ('cepo', .42, (.5, .55, .85), 'A las patas'), ('boleadora', .50, (.5, .5, .85), 'Con las dos pistolas'), ('campo_minado', .9, (.5, .55, .9), 'Termina mareado'), ('marcar_presa', .42, (.5, .5, .85), 'Con el rifle, y primero con la nariz'), ('mordisco', .26, (.5, .5, .8), 'También sirve para pegar'), ('jauria', .10, (.5, .5, .95), 'Aguantó la respiración')])]
GE = [('Lo que siente', None, None, [('g_emo1', 1.2, (.5, .40, .74), 'Se ríe con la guata'), ('g_emo1', 3.1, (.5, .40, .74), 'Intenta enojarse'), ('g_emo1', 4.5, (.5, .40, .74), 'No le sale: pide perdón'), ('g_emo1', 6.95, (.5, .40, .74), 'Triste'), ('g_emo1', 10.4, (.5, .42, .7), 'Orgulloso de su bastón'), ('g_baile', 2.5, (.5, .45, .70), 'Baila')]),
      ('Cuando nadie lo apura', None, None, [('g_ocio1', 1.64, (.5, .45, .72), 'Se sacude'), ('g_ocio1', 4.6, (.5, .40, .74), 'Le busca dueño a lo perdido'), ('g_ocio2', 1.3, (.52, .45, .72), '¿Me lo tiras?'), ('g_ocio2', 7.4, (.5, .40, .80), 'Una mariposa'), ('g_juega', 2.35, (.5, .45, .66), '¡Juguemos!'), ('g_pato', 2.7, (.5, .36, .74), 'Su pato de madera'), ('g_duerme', 1.8, (.5, .45, .74), 'Se sienta'), ('g_duerme', 6.4, (.5, .55, .70), 'Sueña que persigue algo'), ('g_monta', 1.6, (.5, .45, .70), 'Montado')])]
QUE = {'chaman': ('SUS QUINCE HABILIDADES', 'Golden Retriever, Chamán', CH), 'clases': ('SUS OTRAS DOS CLASES', 'Con sus propios efectos: agua de playa y balas de verdad', CL), 'gestos': ('CÓMO ES', 'El que trae todo de vuelta', GE)}
def hacer(cual, sale, tira=None):
    tit, sub, G = QUE[cual]; W, M, S = 2400, 48, 20; o = Image.new('RGB', (W, 12000), FONDO); d = ImageDraw.Draw(o); y = M; T = []
    d.text((W//2, y + 56), tit, font=mo(92, 900), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(8, 20, 20)); d.text((W//2, y + 138), sub + '. Filmado adentro del juego', font=mo(36, 600), fill=TX, anchor='mm'); y += 196
    for rot, casa, n, H in G:
        d.text((M + 4, y + 26), rot.upper(), font=mo(46, 900), fill=OR, anchor='lm'); y += 66; filas = [H[:3], H[3:]] if len(H) == 5 else [H[i:i + 3] for i in range(0, len(H), 3)]
        for fi in filas:
            ww = (W - 2*M - (len(fi) - 1)*S)//len(fi); hh = round(ww*(.60 if len(fi) == 3 else .50))
            for k, (h, s, (cx, cy, pa), que) in enumerate(fi):
                a_, t_, nom = (h, s, que) if casa is None else (n, parte(n, h) + s, nombre(casa, h)); im = cuadros(a_, [t_])[t_]; T.append(im.resize((480, 270), Image.LANCZOS)); x0 = M + k*(ww + S); a = W0*pa; b = a*hh/ww
                if b > H0: b = H0; a = b*ww/hh
                l = min(max(0, cx*W0 - a/2), W0 - a); t = min(max(0, cy*H0 - b/2), H0 - b); q = im.crop((round(l), round(t), round(l + a), round(t + b))).resize((ww, hh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
                g = np.array(q).astype(np.float32); al = np.clip((np.arange(hh) - hh + 160)/160, 0, 1)[:, None, None]**1.2*.88; q = Image.fromarray((g*(1 - al) + np.array(FONDO)*al).astype(np.uint8)); ma = Image.new('L', (ww, hh), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, ww - 1, hh - 1), 26, fill=255); o.paste(q, (x0, y), ma)
                d.text((x0 + 24, y + hh - (74 if casa else 42)), nom, font=mo(40, 800), fill=OR, anchor='lm')
                if casa: d.text((x0 + 24, y + hh - 32), que, font=mo(27, 600), fill=TX, anchor='lm')
            y += hh + S
        y += 22
    o = o.crop((0, 0, W, y - 40 + M)); o.save(sale, quality=88); print(o.size, os.path.getsize(sale)//1024, 'KB')
    if tira: t = Image.new('RGB', (480*5, 270*math.ceil(len(T)/5))); [t.paste(q, (480*(j % 5), 270*(j//5))) for j, q in enumerate(T)]; t.save(tira, quality=88)
if __name__ == '__main__': hacer(*sys.argv[1:4])
