"""Compila el relieve de los dos reinos. Python 3, numpy y scipy. No cambia el atlas base."""
import base64
import json
import hashlib
from pathlib import Path
import zlib

import numpy as np
from scipy import ndimage as nd

RAIZ = Path(__file__).resolve().parents[1] / 'juego/datos'
MUNDO = RAIZ / 'mundo'
INDICE = json.loads((MUNDO / 'indice.json').read_text())
PUESTOS = json.loads((RAIZ / 'aventura.json').read_text())['puestos']
# Centro, semiejes y cota de cada pradera. Las que comparten cota se unen.
LLANOS = {
    'gatos': [(202,496,77,31,15),(258,473,41,32,15),(165,514,33,26,15),
              (166,377,57,33,12),(273,365,54,31,12),(153,267,48,27,12),
              (341,215,50,23,14),(415,279,46,25,12),(543,270,38,26,12),
              (410,414,30,25,12),(309,549,46,28,12),(196,197,26,21,20)],
    'perros': [(2264,466,67,29,15),(2212,489,46,32,15),(2278,420,30,45,15),
               (2224,304,38,34,13),(2176,255,44,32,13),(2143,174,37,31,14),
               (1971,156,31,24,22),(1828,327,40,24,13),(1881,198,36,22,15),
               (1943,477,39,19,10),(2104,499,27,25,13),(2029,376,31,19,9)]
}
# Especie, centro y radios. 1 roble clásico, 2 conífera, 3 cerezo.
BOSQUES = {
    'gatos': [(1,129,431,62,48),(3,235,421,53,40),(2,341,453,52,52),
              (3,222,550,50,40),(1,372,569,50,46),(2,555,439,52,42),
              (1,270,301,58,38),(3,117,322,54,32),(2,166,162,77,54),
              (3,297,169,48,47),(2,468,236,47,43),(1,579,239,49,42)],
    'perros': [(1,2154,458,47,53),(2,2242,532,62,53),(3,2306,372,50,49),
               (2,2205,365,45,51),(3,2117,546,48,45),(1,2283,268,56,56),
               (2,2161,123,54,50),(3,2206,202,41,42),(1,2068,211,68,58),
               (2,1987,119,61,55),(3,1849,253,56,40),(1,1912,396,55,46)]
}


def codificar(datos):
    return base64.b64encode(zlib.compress(datos, 9)).decode('ascii')


def filas(lista, paso):
    for i in range(0,len(lista),paso):
        yield lista[i:i+paso]


def compilar(bando, origen, salida):
    partes = {}
    h = np.zeros((216,216),dtype=int)
    firme = np.zeros_like(h,dtype=bool)
    fijo = np.zeros_like(firme)
    faroles = set()
    caminos = np.zeros_like(firme)
    def celda(x,z):
        return int(z//3), int((x-origen)//3)
    for zona in INDICE['zonas']:
        if zona['bando']!=bando:
            continue
        for p in zona.get('partes',[zona]):
            archivo = p['archivo']
            datos = partes[archivo] = json.loads((MUNDO/archivo).read_text())
            for nombre,paso in [('cubos',8),('losas',9)]:
                for x,y,z,l,*resto in filas(datos[nombre],paso):
                    clase = resto[-1]%4
                    if clase==3:
                        continue
                    if l==1 and resto[:3]==[255,226,140]:
                        faroles.add((x,z))
                    if l!=3:
                        continue
                    k = celda(x,z)
                    cima = y+(3 if paso==8 else resto[0])
                    if cima>=h[k]:
                        h[k],firme[k] = cima,clase==0
                        r,g,b = [(resto[-1]>>n)&255 for n in (18,10,2)]
                        caminos[k] = r>g>b and r>150 and r-b>45
            for x,_,z,*_ in datos['luces']:
                fijo[celda(x,z)] = True
    z,x = np.indices(h.shape)*3+1
    x += origen
    def distancia(a,b):
        return np.hypot(x-a,z-b)
    def elipse(a,b,w,l):
        return np.hypot((x-a)/w,(z-b)/l)
    # Mantener el cruce del pantano, plazas fortificadas y luces de los poblados.
    fijo |= (distancia(486,517)<58)|(distancia(454,145)<32)|(distancia(1840,306)<31)
    fijo |= ~firme
    nueva = h.copy()
    claros = np.zeros_like(firme)
    # La envolvente a una unidad por celda da pendientes caminables desde cada claro.
    # Se calcula sobre el reino entero antes de cortar en archivos.
    for a,b,w,l,cota in LLANOS[bando]:
        radio = elipse(a,b,w,l)
        interior = (radio<=1)&firme
        borde = nd.distance_transform_edt(~interior)
        tolerancia = np.floor(borde*0.86).astype(int)
        ajuste = np.clip(nueva,cota-tolerancia,cota+tolerancia)
        area = (borde<12)&~fijo&~claros
        nueva[area] = ajuste[area]
        claros |= interior&~fijo
    # Evitar crear precipicios junto a celdas protegidas. Solo se limitan
    # desniveles que antes se podían recorrer andando.
    for _ in range(60):
        antes = nueva.copy()
        for eje in (0,1):
            for sentido in (-1,1):
                vecino = np.roll(nueva,sentido,eje)
                dif = np.maximum(1,abs(h-np.roll(h,sentido,eje)))
                nueva = np.clip(nueva,vecino-dif,vecino+dif)
                nueva[fijo] = h[fijo]
        if np.array_equal(antes,nueva):
            break
    centro = INDICE['aparicion'][bando]
    cx,cz = centro['x'],centro['z']
    plaza = (abs(x-cx)<=12)&(abs(z-cz)<=12)
    nueva[plaza] = centro['y']
    libre = firme&~fijo&~nd.binary_dilation(caminos)&~nd.binary_dilation(claros,iterations=2)
    libre &= nd.distance_transform_edt(firme)>=2
    libre &= (distancia(cx,cz)>30)&(distancia(486,517)>66)
    for p in PUESTOS+INDICE['monstruos']:
        if origen<=p['x']<origen+648:
            libre &= distancia(p['x'],p['z'])>(6 if p in PUESTOS else 3)
    rng = np.random.default_rng(78211+origen)
    arboles = {}
    for especie,a,b,w,l in BOSQUES[bando]:
        zona = elipse(a,b,w,l)+0.08*np.sin(x/9)*np.cos(z/11)
        candidatos = np.argwhere((zona<1)&libre)
        rng.shuffle(candidatos)
        for i,j in candidatos:
            if zona[i,j]>0.78 and rng.random()<0.55:
                continue
            alto = int(rng.choice([6,7,8,10,12],p=[.28,.32,.20,.14,.06]))
            radio = 3.12+0.44*(alto-6)
            if any((3*(u-i))**2+(3*(v-j))**2 < (radio+r+(6 if e!=especie else 0))**2
                   for (u,v),(e,_,r) in arboles.items() if abs(u-i)<7 and abs(v-j)<7):
                continue
            arboles[i,j] = especie,alto,radio
    # Las listas de índices se empaquetan para evitar guardar una segunda copia del mundo.
    for archivo,datos in partes.items():
        plantas = []
        registro = {'sha':hashlib.sha256((MUNDO/archivo).read_text().encode()).hexdigest()}
        for nombre,paso in [('cubos',8),('losas',9)]:
            borrar = bytearray()
            for v in filas(datos[nombre],paso):
                xx,yy,zz,l = v[:4]
                k = celda(xx,zz)
                if v[-1]%4==3:
                    quitar = nueva[k]!=h[k] or v[4:7]==[220,56,52] or (claros[k] and l>0.55)
                elif l==1:
                    # Mantener los faroles y los detalles de madera que no
                    # pertenecen a las copas ni invaden la nueva planicie.
                    madera = 67<=v[4]<=72 and v[5]<60 and v[6]<50
                    quitar = (xx,zz) not in faroles and (not madera or claros[k] or nueva[k]!=h[k])
                else:
                    quitar = l==3 and nueva[k]!=h[k]
                    if quitar and yy+(3 if paso==8 else v[4])==h[k]:
                        quitar = 2+int(nueva[k])
                    if l==3 and yy==0 and k in arboles:
                        e,alto,_ = arboles[k]
                        plantas.extend([xx+1,zz+1,int(nueva[k]),e,alto])
                borrar.append(int(quitar))
            registro[nombre] = codificar(borrar)
        registro['plantas'] = plantas
        salida[archivo] = registro
    print(bando,len(arboles),sum(a>=10 for e,a,r in arboles.values()),'grandes')
    for a,b,w,l,cota in LLANOS[bando]:
        radio = nd.distance_transform_edt((nueva==cota)&firme&~fijo&claros)*(elipse(a,b,w,l)<=1)
        i,j = np.unravel_index(radio.argmax(),h.shape)
        print(x[i,j],z[i,j],cota,'radio',int(3*radio.max()))
    assert sum(len(salida[f]['plantas'])//5 for f in partes)==len(arboles)


if __name__=='__main__':
    atlas = {}
    compilar('gatos',0,atlas)
    compilar('perros',1728,atlas)
    (RAIZ/'praderas.json').write_text(json.dumps(atlas,separators=(',',':'))+'\n')
