"""Los nueve ataques de Ocho, el Tigre Muay Thai, en el formato con que pelean los monstruos de técnicas (ataques_monstruos.py, criatura_tecnica.gd).

Escribe juego/datos/ataques_tigre_muay_thai.json, que lee juego3d/combate/tigre_muay_thai.gd. Corre las mismas pruebas que los demás: que se alcance a
salir caminando, tope de daño y nunca más de 2 s sin mando.     python3 ocho_tecnicas.py

Lo que entiende solo tigre_muay_thai.gd:   cono: grados del golpe «propio», al frente    seguidos: el aviso del piso dura hasta la última patada    canta: Se acuerda"""
import json, os, sys
RAIZ = os.environ.get('JUEGO', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path.insert(0, f'{RAIZ}/herramientas')
import ataques_monstruos as AM
from ataques_monstruos import g, ataque
GATO, ALTO = 1.83, 1.964          # bloques que mide un gato; lo que mide el modelo
GATOS = 2.0          # <- su tamaño: dos gatos, como en el póster
E = round(GATOS*GATO/ALTO, 2); GLB = f'{RAIZ}/arte3d/monstruos/tigre_muay_thai/modelo.glb'
P = lambda t, m, *e, r, **k: g(t, m, *e, forma='propio', r=r, **k); F = lambda t, m, *e, largo, ancho, **k: g(t, m, *e, forma='franja', largo=largo, ancho=ancho, **k)
V_CAMINA, V_CORRE = 2*.235/(.60*1.05), .48/(.32*.62)          # los mismos números que ocho_vida.py: a esa velocidad los pies no patinan
TIGRE = dict(id='tigre_muay_thai', nombre='Tigre Muay Thai', modelo=GLB, rival=None, escala=E, raiz='Ocho', camina=round(V_CAMINA*E, 2), corre=round(V_CORRE*E, 2), corre_desde=2.3, ficha=dict(nivel=46, rango='minijefe', velocidad=3.4, alto=round(GATOS*GATO, 2), radio=.85, alcance=2.1), respiro=(.45, .90),
    gestos=dict(Sombra=2, Cosquillas=1.5, Saludo=1.5, Falta_una=2), sorpresa=('Te_vio', 1.0, 4.0), gana=('Victoria', 1.0, 8.0), quieto=('Guardia', 1.0), aparte={},
    ataques=dict(
        punos=ataque('Punos', 'Uno, dos y codo', [g(.64, .35), g(.98, .35), g(1.40, .55)], z=1.05, de=0, hasta=2.9, peso=4, espera=2.6, aviso=.70, corta=1.75, entra=.9, grupo='basico',
            esquiva='Echa la cadera atrás antes del primer puño: sal de su frente.'),
        rodilla=ataque('Rodilla_voladora', 'Rodilla voladora', [g(1.13, 1.4, ('aturdido', 1.0), r=1.4)], z=.95, de=2.8, hasta=8.0, peso=3.0, espera=10, aviso=1.30, corta=2.05, entra=5.8, viaja=(.86, 1.12),
            esquiva='Cuando se agacha y se le prende la rodilla, sal del círculo: cae donde estabas.'),
        gancho=ataque('Gancho_remolino', 'Gancho remolino', [P(1.16, 1.2, ('elevado', .9, 1.9), r=2.6)], z=.80, de=0, hasta=2.8, peso=2.2, espera=11, aviso=1.35, corta=2.2, entra=.3,
            esquiva='Se enrosca entero antes de subir girando: aléjate del círculo.'),
        alta=ataque('Raya_alta', 'Raya alta', [F(1.10, 1.1, ('marcado', 5.0, 25), largo=9.0, ancho=.95)], z=2.4, de=2.4, hasta=8.5, peso=2.4, espera=9, aviso=1.20, corta=1.75, entra=.3,
            esquiva='Junta la tinta en la cadera y dispara derecho: hazte a un lado de la línea. Si te da quedas marcado y todo te duele más.'),
        rasante=ataque('Raya_rasante', 'Raya rasante', [F(1.22, 1.0, ('derribado', .7), largo=9.0, ancho=1.15, salta=1)], z=2.4, de=2.4, hasta=8.5, peso=2.2, espera=10, aviso=1.30, corta=1.85, entra=.3,
            esquiva='Corre por el piso: salta justo cuando llega, o hazte a un lado.'),
        zarpazo=ataque('Zarpazo_gigante', 'Zarpazo gigante', [P(1.27, 1.4, ('empujado', .35, 4.0), r=4.0)], z=1.0, de=0, hasta=3.8, peso=2.0, espera=13, aviso=1.60, corta=2.1, entra=.4, cono=130,
            esquiva='Abre los brazos y ruge: pega en todo su frente. Pásate a su espalda.'),
        canillas=ataque('Tres_canillas', 'Tres canillas', [P(1.0, .45, ('frenado', 2.5, 40), r=2.9), P(1.36, .50, r=2.9), P(1.84, .80, ('empujado', .30, 2.4), r=2.9)], z=.95, de=0, hasta=2.8, peso=2.4, espera=9, aviso=1.25, corta=2.55, entra=.4, cono=150, seguidos=1,
            esquiva='Son tres: abajo, al medio y arriba. La primera te frena; sal antes o quédate a su espalda.'),
        acuerda=ataque('Se_acuerda', 'Se acuerda', [], z=1.0, de=0, hasta=9.0, peso=1.3, espera=24, aviso=0, corta=3.2, entra=0, vida=.75, canta=dict(desde=.45, hasta=2.48, corta_con=3, da=dict(s=8, valor=25)),
            esquiva='Se ríe acordándose de sus victorias: pégale tres veces antes de que ruja y no se enciende.'),
        ocho=ataque('Las_ocho', '¡Las ocho!', [P(2.57, 1.9, ('derribado', 1.1), r=5.8)], z=1.0, de=0, hasta=6.0, peso=6, espera=30, aviso=2.75, corta=4.75, entra=.2, vida=.40, abierto=(3.05, 4.35),
            esquiva='Cuando le sale la cara gigante, corre lejos. Después queda reventado: es tu momento.'),
    ))
def arma():
    A = {k: v for k, v in TIGRE['ataques'].items() if v['golpes']}; AM._ATAQUES = dict(tigre_muay_thai=[v['clip'] for v in A.values()]); J = AM.arma(dict(TIGRE, ataques=A)); c = TIGRE['ataques']['acuerda']
    J['ataques']['acuerda'] = dict({k: v for k, v in c.items() if v not in (None, [], '') and k not in ('viaja', 'despues', 'agarre')}, golpes=[], fijas=[], ritmos=[[0.0, 1.0]], dura=c['corta'], total=0, sin_mando=0); return J          # no le pega a nadie: no pasa por las cuentas del golpe
def escribe():
    J = arma(); json.dump({'tigre_muay_thai': J}, open(f'{RAIZ}/juego/datos/ataques_tigre_muay_thai.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for a in J['ataques'].values(): print(f"{a['nombre']:18} daño {a.get('total', 0):<5} avisa {a.get('aviso', 0):<5} prepara a {a['ritmos'][0][1]:<6} dura {a.get('dura', 0):<5} sin mando {a.get('sin_mando', 0)}")
    f = J['ficha']; print('vida', f['vida'], 'ataque', f['ataque'], 'alto', f['alto'], 'escala', f['escala'], 'con efectos', len(J['con_efectos'])); return J
if __name__ == '__main__': escribe()
