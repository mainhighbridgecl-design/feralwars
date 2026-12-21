import json, zlib, base64, sys
import os
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=json.load(open(REPO+'/juego/datos/praderas.json'))
def leer(archivo):
    texto=open(REPO+'/juego/datos/mundo/'+archivo,newline='').read()
    d=json.loads(texto)
    plano=P.get(archivo)
    arboles={}
    if plano:
        import hashlib
        assert hashlib.sha256(texto.replace('\r\n','\n').encode()).hexdigest()==plano['sha'], 'sha'
        cubos=[];losas=[]
        for campo in ('cubos','losas'):
            origen=d[campo]
            if not origen: continue
            paso=8 if campo=='cubos' else 9
            destino=cubos if paso==8 else losas
            marcas=zlib.decompress(base64.b64decode(plano[campo]))
            assert len(marcas)*paso==len(origen)
            ini=0
            for i,m in enumerate(marcas):
                if m==0: continue
                j=i*paso
                if j>ini: destino.extend(origen[ini:j])
                ini=j+paso
                if m>1:
                    h=m-2; x=origen[j]; z=origen[j+2]; tapa=origen[ini-1]; base=h-h%3
                    for y in range(0,base,3): cubos.extend([x,y,z,3,112,87,69,tapa if y+3==h else 0])
                    if h>base: losas.extend([x,base,z,3,h-base,112,87,69,tapa])
            destino.extend(origen[ini:])
        pl=plano['plantas']
        for i in range(0,len(pl),5):
            x,z,y,e,a=pl[i:i+5]
            arboles[(x,z)]=dict(y=y,especie=e,alto=a)
            for n in range(y,y+int(-(-a*0.54//1))): cubos.extend([x,n,z,1,87,49,57,0])
        d['cubos']=cubos; d['losas']=losas
    return d, arboles

def alturas(d):
    """tope por celda de 3 (x,z) -> (y, clase)"""
    top={}
    c=d['cubos']
    for i in range(0,len(c),8):
        if c[i+3]!=3: continue
        k=(c[i]//3*3,c[i+2]//3*3); y=c[i+1]+3
        if y>top.get(k,(-1,0))[0]: top[k]=(y,c[i+7]&3)
    l=d['losas']
    for i in range(0,len(l),9):
        k=(l[i],l[i+2]); y=l[i+1]+l[i+4]
        if y>top.get(k,(-1,0))[0]: top[k]=(y,l[i+8]&3)
    return top
