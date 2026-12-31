"""laminas.py carpeta [habilidades|gestos] [muestras]: las dos láminas de sus movimientos, con cuadros de la película a mucha luz. La letra es grande a propósito: Rober mira todo en el celular."""
import os, sys
AQUI = os.path.dirname(os.path.realpath(__file__)); HERR = os.environ.get('HERR', os.path.dirname(AQUI)); [sys.path.insert(0, q) for q in (os.path.join(HERR, 'rottweiler_boceto'), HERR, AQUI)]
import pelicula as P, lamina as LA
from lamina import *
CUA = os.path.join(P.OUT, 'cuadros'); os.makedirs(CUA, exist_ok=True); LA.S = CUA
C2 = (ANCHO - GA)//2
HAB = [('Doble_hachazo', .42, 'Doble hachazo', 'Dos golpes del mismo martillo.'), ('Torbellino', .60, 'Torbellino', 'Gira tres veces con las dos abiertas.'), ('De_lado', .26, 'Hachazo de lado', 'Una siega a la altura de la rodilla.'), ('Voladora', .80, 'Hacha voladora', 'La lanza, y vuelve sola a su mano.'), ('Ejecutar', .47, 'Ejecutar', 'Los filos pasan de rojo a blanco. Y baja.'),
       ('Rabia', .86, 'Rabia', 'Ruge y se le encienden las brasas.'), ('Salto_furioso', .30, 'Salto furioso', 'Cae con las dos hachas.'), ('Cabezazo', .34, 'Cabezazo', 'Entra con los dos cuernos.'), ('Pisoton', .36, 'Pisotón furioso', 'Todo lo que está cerca salta.'), ('Frenesi', 1.16, 'Frenesí', 'Golpea sus propias hachas hasta dejarlas blancas.'),
       ('Grunido', .62, 'Gruñido', 'Baja la cabeza y avisa.'), ('Segundo_aire', 1.52, 'Segundo aire', 'Le echa carbón a su pecho y revive.'), ('Reto', .24, 'Rugido de reto', 'Golpea su yunque y te apunta.'), ('Hierro', .68, 'Aguante de hierro', 'Cruza las hachas y aguanta.'), ('Imparable', .96, 'Imparable', 'Escarba como toro y ya no lo frena nadie.')]
GES = [('Risa', 1.02, 'Se aguanta la risa', 'El fuelle lo delata.'), ('Baile_loop', 1.50, 'Danza de los herreros', 'Muy serio. Con la lengua afuera.'), ('Afila', 1.28, 'Arregla su filo', 'Usa la otra hacha de martillo.'), ('Sorpresa', .16, 'Se asusta', 'Y se le abre el horno.'), ('Tristeza', 1.46, 'Se apaga', 'Sopla la última brasa.'), ('Carino', 1.72, 'Hace un lugar', 'Es su manera de querer.'),
       ('Se_sienta', 2.60, 'Se sienta', 'Se calienta las manos en su pecho.'), ('Enojo', 1.80, 'Avisa', 'Uno, dos… y tres.'), ('Secreto', 3.80, 'Deja una brasa', 'Para el que no tiene leña.'), ('Dormido_loop', 2.0, 'Y se queda a dormir', 'Donde duerme no hace frío.')]
CORTE = dict(Voladora=0)                                        # las fotos angostas que no se cortan por el medio: desde qué punto
def saca(L_, ms):
    os.environ['MUESTRAS'] = str(ms); GU = P.guion(); I = {e['clip'][0][0]: i for i, e in enumerate(GU)}
    for c, t, *_ in L_:
        f = f'{CUA}/{c}.png'
        if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(P.GLB): continue
        r = P.Rodaje(I[c]); tv = min(np.arange(0, r.largo(), 1/120), key=lambda x: abs(r.reloj(float(x)) - t)); im = Image.fromarray(r.cuadro(float(tv), letrero=False, solo=True)); im = im.crop((CORTE[c], 0, CORTE[c] + 934, 720)) if c in CORTE else im; im.save(f); print(c, flush=True)
def habilidades(sal):
    im = fondo(9000); y = titulo(im, 40, 'CÓMO PELEA', 'Pega como en el yunque: levanta, espera un pelo y baja con todo. Sus quince habilidades de Berserker, ya en movimiento.'); y = int(y)
    for k, (ra, col) in enumerate((('Hachas', (255, 120, 80)), ('Furia', (255, 160, 60)), ('Aguante', (176, 196, 226)))):
        d = ImageDraw.Draw(im); d.text((MA, y), ra, font=IT(80), fill=col); d.line([(MA + IT(80).getlength(ra) + 34, y + 58), (W - MA, y + 58)], fill=(112, 78, 42), width=3); y += 118; Q = HAB[5*k:5*k + 5]
        y = fila(im, y, [(c, ti, tx) for c, t, ti, tx in Q[:2]], C2, t=52, tt=38) + 26; y = fila(im, y, [(c, ti, tx) for c, t, ti, tx in Q[2:]], C3, h=470, t=46, tt=35) + 40; y = int(y)
    return termina(im, y - 20, f'{sal}/Rottweiler 6 habilidades.jpg', 'Son cuadros del modelo que se mueve. En el juego la luz se verá más simple.')
def gestos(sal):
    im = fondo(9000); y = int(titulo(im, 40, 'CUANDO NO PELEA', 'Lo que siente no se le nota en la cara: se le nota en la fragua que lleva en el pecho.'))
    for k in range(0, 8, 2): y = int(fila(im, y, [(c, ti, tx) for c, t, ti, tx in GES[k:k + 2]], C2, t=52, tt=38) + 30)
    d = ImageDraw.Draw(im); d.text((MA, y), 'Su secreto', font=IT(80), fill=ORO); d.line([(MA + IT(80).getlength('Su secreto') + 34, y + 58), (W - MA, y + 58)], fill=(112, 78, 42), width=3); y += 118; y = fila(im, y, [(c, ti, tx) for c, t, ti, tx in GES[8:]], C2, t=52, tt=38) + 20
    return termina(im, y, f'{sal}/Rottweiler 7 gestos.jpg', 'Son cuadros del modelo que se mueve. En el juego la luz se verá más simple.')
if __name__ == '__main__':
    cu = sys.argv[2] if len(sys.argv) > 2 else 'habilidades'; saca(HAB if cu == 'habilidades' else GES, int(sys.argv[3]) if len(sys.argv) > 3 else 24); globals()[cu](sys.argv[1])
