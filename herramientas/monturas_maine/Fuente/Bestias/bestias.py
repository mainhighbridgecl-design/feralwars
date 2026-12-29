"""Feral Wars · Monturas de nivel 30 y 50. Genera mallas de nodos articulados en ejes Godot.
Uso: python3 bestias.py jabali|dragon_esmeralda destino.glb
Las utilidades geométricas y el diseño del estribo provienen del Lobo del mismo proyecto.
"""
from math import *
import numpy as np, random, sys,json,struct
from pathlib import Path
def V(v):return np.asarray(v,float)
def n(v):return v/max(np.linalg.norm(v),1e-9)
def rgb(c):return V([int(c[j:j+2],16)/255 for j in (0,2,4)]) if isinstance(c,str) else V(c)
seed=random.Random(145)
X,Y,Z=np.eye(3)
dragon=sys.argv[1]=='dragon_esmeralda'
assert sys.argv[1] in ('jabali','dragon_esmeralda')
nombre='Dragon Esmeralda' if dragon else 'Jabali'
gold,high,bright,bronze,steel,ink='E9A648 FFE7A0 FFFDE1 985528 BE6E29 241329'.split()
ivory,black,leather,hide,tan='FFF3CF 100E1D 6F3427 391C27 AC6235'.split()
if dragon:
    skin,sun,honey,umber,brown,deep,dark='12856C 2DB58A 79DE9F 12586A 0A4B56 0B3B4E 072E3F'.split()
    cream,sand='FFE199 D9944A'.split()
    navy,azure,teal,sea,jewel,aqua='711833 CD3240 AD2034 962438 48FCD8 B9FFF7'.split()
else:
    skin,sun,honey,umber,brown,deep,dark='6C3C32 965038 C67B44 482634 4D2E2A 321D26 221826'.split()
    cream,sand='F6C080 B56D46'.split()
    navy,azure,teal,sea,jewel,aqua='13463F 31A479 1F7753 236949 F7A22F FFFF9A'.split()
nodes={}
def use(k):
 global cur
 cur=nodes[k]
def node(k,o=(0,0,0),p=None):
 nodes[k]=[V(o),p,[],[],[]];use(k)
def tri(a,b,c,color,out,sm=0,ct=None):
 a,b,c=map(V,(a,b,c))
 N=np.cross(b-a,c-a)
 if N@N<1e-16:return
 N=n(N)
 if N@out<0:b,c=c,b;N=-N
 cur[2].extend(x-cur[0] for x in (a,b,c))
 cur[3].extend([n(N*(1-sm)+n(x-ct)*sm) for x in (a,b,c)] if sm else [N]*3)
 cur[4].extend([rgb(color)*seed.uniform(.962,1.034)]*3)
def clr(c,i,j=0,v=Y):return c(i,j,v) if callable(c) else c[i%len(c)] if isinstance(c,list) else c
def loft(pts,col,K=12,ax=Z,u=X,sm=.2):
 C=[V(p[:3]) for p in pts];R=[]
 for i,p in enumerate(pts):
  t=n(C[min(i+1,len(C)-1)]-C[max(i-1,0)]) if ax is None else ax
  v=n(np.cross(t,u if abs(t@u)<.97 else (Y if abs(t@Y)<.97 else Z)))
  w=np.cross(v,t)
  R.append([C[i]+w*p[3]*cos(2*pi*j/K)+v*p[4]*sin(2*pi*j/K) for j in range(K)])
 for i,(r,s) in enumerate(zip(R,R[1:])):
  ct=(C[i]+C[i+1])*.5
  for j in range(K):
   a,b,c,d=r[j-1],r[j],s[j],s[j-1]
   out=(a+b+c+d)/4-ct;cc=clr(col,i,j,out)
   if (i+j)%2:a,b,c,d=b,c,d,a
   tri(a,b,c,cc,out,sm,ct);tri(c,d,a,cc,out,sm,ct)
 for j in range(K):
  for i,k in [(0,1),(-1,-2)]:tri(C[i],R[i][j],R[i][j-1],clr(col,i),C[i]-C[k])
def egg(o,dim,col,K=10,H=6):
 a,b,c=dim
 loft([(*(V(o)-Y*b*cos(i*pi/H)),a*sin(i*pi/H),c*sin(i*pi/H)) for i in range(H+1)],col,K,Y,X,.42)
def tube(P,r,c,K=7,u=X):
 if np.isscalar(r):r=[r]*len(P)
 loft([(*x,a,a) for x,a in zip(P,r)],c,K,None,u,.18)
def tuft(a,b,w,c,d=None,h=(0,0,0),u=X,f=.65):
 a,b=V(a),V(b);q=.55*a+.45*b+V(h)
 loft([(*a,w*.74,w*f*.82),(*q,w,w*f),(*b,0,0)],[c,d or c],6,None,u,0)
def face(points,col,out=Z,d=.01):
 P=list(map(V,points));m=sum(P)/len(P)+n(out)*d
 for i,a in enumerate(P):tri(a,P[i-1],m,clr(col,i),out)
def gem(c,w,h,N=Z,u=X):
 c=V(c)
 for i,(r,z,dep,cl) in enumerate([(1,0,.42,[gold,bronze,gold,high]),(.76,.25,.31,ink),(.56,.39,.44,[jewel,teal,sea,aqua])]):
  face([c+N*z*w+v*r for v in (Y*h,u*w,-Y*h,-u*w)],cl,N,w*dep)
def ring(c,r,t,col,N=Z,K=18):
 u=X if abs(X@N)<.8 else Z;v=np.cross(N,u)
 tube([c+r*(u*cos(i*2*pi/K)+v*sin(i*2*pi/K)) for i in range(K+1)],t,col,6,N)
def write(path):
 B=bytearray();A=[];W=[];O=[];M=[]
 def data(v):
  a=np.asarray(v,dtype='<f4');W.append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,target=34962));B.extend(a.tobytes())
  A.append(dict(bufferView=len(W)-1,componentType=5126,type='VEC3',count=len(a),min=a.min(0).tolist(),max=a.max(0).tolist()));return len(A)-1
 for k,(o,p,v,m,c) in nodes.items():
  b=dict(name=k,translation=(o-nodes[p][0] if p else o).tolist())
  if k in ['parpados','garganta']:b['scale']=[1,.002,1]
  kids=[i for i,s in enumerate(nodes.values()) if s[1]==k]
  if kids:b['children']=kids
  if v:
   b['mesh']=len(M);c=np.clip(V(c),0,1);linear=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
   M.append(dict(name=k,primitives=[dict(attributes=dict(POSITION=data(v),NORMAL=data(m),COLOR_0=data(linear)),material=0)]))
  O.append(b)
 D=dict(asset=dict(version="2.0",generator="Feral Wars | "+nombre),scene=0,scenes=[dict(nodes=[i for i,s in enumerate(nodes.values()) if not s[1]])],nodes=O,materials=[dict(name=nombre,doubleSided=True,pbrMetallicRoughness=dict(roughnessFactor=.8,metallicFactor=0))],meshes=M,accessors=A,bufferViews=W,buffers=[dict(byteLength=len(B))])
 j=json.dumps(D,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 Path(path).write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(j)+len(B),len(j),0x4e4f534a)+j+struct.pack('<2I',len(B),0x004e4942)+B)
 print('Nodos',len(O),'triángulos',sum(len(a[2])//3 for a in nodes.values()))
def S(x,y,z):return V((s*x,y,z))

def scute(p,l,w,c,d,normal,along):
 p=V(p); N=n(V(normal)); v=n(V(along)); h=n(np.cross(N,v))
 rim=[p+v*(l*a)+h*(w*b) for a,b in [(-.47,0),(-.24,.83),(.22,1),(.65,.59),(1,0),(.65,-.59),(.22,-1),(-.24,-.83)]]
 face(rim,[c,c,c,d,d,d,c,c],N,w*.47)

def banded(P,R,palette,k=10,u=X):
 for j in range(len(P)-1):
  a,b=V(P[j]),V(P[j+1]); w,t=R[j],R[j+1]; diff=b-a
  tube([a-.1*diff,a,a+.37*diff,b],[w*.93,w*1.02,w*.94+t*.06,t],palette[j],k,u)

# Torso independiente de la grupa y de la cruz. Se estrecha bajo el asiento.
node('cuerpo',(0,1.02,0))
if dragon:
 rings=[(0,.929,-1.24,.17,.19),(0,.947,-1.08,.344,.251),(0,.959,-.8,.428,.34),(0,.95,-.51,.412,.302),(0,.944,-.272,.365,.298),(0,.939,0,.372,.345),(0,.97,.25,.41,.375),(0,1.026,.54,.474,.41),(0,1.04,.745,.478,.465),(0,1.103,.933,.341,.4),(0,1.192,1.05,.242,.281)]
else:
 rings=[(0,.917,-1.218,.145,.169),(0,.928,-1.136,.356,.292),(0,.956,-.826,.502,.396),(0,.905,-.543,.461,.375),(0,.882,-.273,.404,.383),(0,.88,0,.4,.371),(0,.91,.245,.444,.439),(0,.965,.476,.493,.53),(0,1.013,.744,.529,.561),(0,1.053,.948,.425,.486),(0,1.074,1.149,.277,.344)]
def plum(i,j,v):
 if v[1]<-.25:return cream if dragon else umber
 if v[1]<-.15:return sand if dragon else brown
 return ([sun,skin,skin,skin,umber,skin][j%6] if dragon else [skin,skin,sun,skin,brown,brown,umber,brown][j%8])
loft([(0,.949,-.697,.315,.219),*rings[3:7],(0,.97,.52,.384,.325)],plum,16,sm=.43)
node('grupa',(0,.974,-.48),'cuerpo')
loft([*rings[:5],(0,.914,-.09,.26,.24)],plum,16,sm=.41)
node('pecho',(0,1.04,.416),'cuerpo')
loft([(0,.936,-.02,.26,.26),*rings[6:]],plum,16,sm=.42)
# Las extremidades comparten ejes de flexión, pero no la misma silueta.
for s,L in [(1,'D'),(-1,'I')]:
 for front in [True,False]:
  t=('del' if front else 'tra')+L
  a=S(.307,1.021,.739) if front else S(.305,.967,-.798)
  b=S(.314,.61,.498) if front else S(.317,.633,-.53)
  c=S(.318,.154,.744) if front else S(.316,.359,-.891)
  p=S(.318,.154,.744 if front else -.797)
  node(t+'_brazo',a,'pecho' if front else 'grupa')
  extra=.0 if dragon else .018
  loft([(*(a+Y*.248),.066,.099),(*(a+Y*.144),.174,.214),(*(a-Y*.047),.194+extra,.234 if front else .253),(*(a*.47+b*.53),.181+extra,.212),(*b,.128,.148),(*(b-Y*.098),.067,.077)],lambda i,j,v:[skin,sun,skin,skin,umber,skin,sun,skin,sun,skin,skin,skin][j%12] if i<4 else brown,12,-Y,sm=.44)
  for j in range(3):
   pt=a*.54+b*.46+Z*.103*(j-1)
   if dragon:scute(pt+S(.166,.016,.016),.151,.056,umber,sun,X*s,V((0,-1,-.47)))
   else:tuft(pt+S(.16,.089,-.044),pt+S(.188,-.095-.038*(j%2),-.017),.051,brown,umber,S(.041,.022,.019),Z,.62)
  node(t+'_ante',b,t+'_brazo')
  if front:
   loft([(*(b+Y*.091),.09,.099),(*b,.135,.146),(*(b*.52+c*.48),.12,.118),(*c,.099,.103)],[skin,brown,deep],10,-Y)
   wear,low=b*.77+c*.23,b*.225+c*.775
  else:
   loft([(*(b+Y*.073),.096,.103),(*b,.132,.122),(*(b*.55+c*.45),.124,.125),(*c,.09,.101),(*(c-Y*.038),.071,.064)],[skin,skin,brown,deep],10,None)
   node(t+'_corvejon',c,t+'_ante')
   tube([c+Y*.041,c,c*.45+p*.55,p],[.072,.107,.101,.097],[brown,deep,dark],10)
   wear,low=c*.881+p*.119,c*.27+p*.73
  g=low-wear
  tube([wear-g*.056,wear,wear+g*.113,wear+g*.32,low-g*.16,low,low+g*.067],[.133,.144,.14,.131,.123,.129,.109],[bronze,high,navy,teal,gold,bronze],10)
  gem((wear+low)/2+S(.132,0,0),.038,.056 if front else .041,X*s,Z)
  node(t+'_pie',p,t+('_ante' if front else '_corvejon'))
  if dragon:
   loft([(*(p+Y*.081),.082,.092),(*(p+S(0,-.023,.014)),.137,.133),(*(p+S(0,-.098,.046)),.15,.15),(*(p+S(0,-.154,.041)),.111,.12)],[skin,umber,deep],12,-Y)
   for k in [-1,0,1]:
    toe=p+S(.104*k,-.069,.164-.031*abs(k))
    loft([(*(toe+Y*.07),.038,.037),(*(toe+Y*.018),.069,.08),(*(toe-Y*.058),.076,.082),(*(toe-Y*.085),.055,.076)],[sun,skin,deep],8,-Y,sm=.42)
    tube([toe+Z*.036,toe+Z*.092-Y*.015,toe+Z*.113-Y*.067],[.044,.031,.001],[gold,ivory],8)
  else:
   loft([(*(p+Y*.091),.086,.088),(*p,.122,.122),(*(p+S(0,-.084,.021)),.131,.116),(*(p+S(0,-.129,.016)),.108,.095)],[deep,brown,dark],10,-Y)
   for k in [-1,1]:
    toe=p+S(.073*k,0,.086)
    loft([(*(toe+V((0,.021,-.017))),.041,.068),(*(toe+V((0,-.043,0))),.071,.117),(*(toe+V((0,-.121,.017))),.076,.148),(*(toe+V((0,-.154,.01))),.066,.144)],lambda i,j,v: '503D40' if i<2 and j in [2,3] else ('281D27' if i<2 else black),9,-Y,sm=.24)
    tube([p+S(.063*k,.028,-.061),p+S(.082*k,-.043,-.122),p+S(.088*k,-.07,-.121)],[.042,.03,.003],deep,7)

# Guarnición de gala. Dar espacio a las botas y a la cola.
node('silla',(0,1.23,0),'cuerpo')
loft([(0,1.17,-.615,.175,.069),(0,1.199,-.405,.354,.112),(0,1.17,-.158,.365,.119),(0,1.194,.118,.35,.143),(0,1.216,.366,.291,.12)],[teal,navy,teal,leather])
loft([(0,1.299,-.321,.175,.10),(0,1.294,-.247,.29,.095),(0,1.271,-.055,.276,.064),(0,1.285,.143,.25,.081),(0,1.338,.238,.168,.111)],[leather,tan,leather,hide],14)
for s in [-1,1]:
 use('silla')
 node('manta_d' if s>0 else 'manta_i',S(.253,1.26,-.32),'cuerpo')
 # Faldones con remate dorado
 def paño(P,C,normal=X):
  face(P,C,normal*s,.006)
  tube(P+[P[0]],.014,gold,6,normal)
 def D(x,y,z):return S(x,y,z)
 for j in range(2):
  t=-.299-.152*j;q=.019*j
  P=[S(.265+q,1.26,t-.26),S(.23+q,1.29,t+.27),S(.37+q,1.151,t+.27),S(.429+q,.925,t+.247),S(.475+q,.807,t),S(.481+q,.923,t-.265),S(.405+q,1.148,t-.27)]
  if j==0: P[4][1]-=.064
  paño(P,navy if not j else teal)
  if j:
   tube([S(.508,.967,t-.244),S(.503,.848,t),S(.461,.964,t+.229)],.01,high,5,X)
   gem(S(.508,1.015,t),.082,.108,s*X,Z)
   for h in [-1.,1.]:
    tube([S(.509,1.113,t+.156*h),S(.526,1.059,t+.104*h),S(.532,.974,t+.095*h),S(.506,.938,t+.067*h)],[.017,.021,.014,.002],high,6,X)
   tube([S(.493,.803,t),S(.493,.744,t),S(.497,.674,t)],[.009,.021,.042],[high,teal],7)
 use('silla')
 # Faldón, cincha y pomo
 tube([S(.181,1.31,-.19),S(.346,1.205,-.176),S(.414,.98,-.064),S(.373,.749,.001),S(.18,.59,.038)],.049,hide,8)
 tube([S(.038,1.397,.226),S(.208,1.351,.186),S(.308,1.202,.083),S(.405,1.156,-.097)],.037,leather,9)
 tube([S(.032,1.422,.226),S(.198,1.379,.181),S(.273,1.268,.14)],.016,gold)
 node('estribo_'+('d' if s>0 else 'i'),S(.41,1.21,.17),'cuerpo')
 # Estribo. Talón libre, base bajo los dedos
 tube([S(.304,1.232,.112),S(.441,1.236,.147),S(.531,1.211,.192)],.035,leather,8)
 E=[S(.416,.976,.204),S(.428,1.127,.196),S(.534,1.225,.201),S(.648,1.128,.201),S(.654,.976,.205)]
 tube(E,.019,gold,7)
 tube([S(.414,.971,.203),S(.658,.971,.203)],.031,bronze,8,Y)
 tube([S(.414,.964,.224),S(.658,.964,.224)],.015,high,8,Y)

use("silla")
egg((0,1.427,.245),(.069,.044,.052),gold)
for s in (-1,1):
 use('pecho')
 # Petral de cuero con broche, sujeto delante del codo.
 tube([S(.411,1.319,.715),S(.476,1.146,.879),S(.392,.9,1.005),S(.272,.791,1.065),S(0,.753,1.09)],.071,navy,9)
 tube([S(.414,1.374,.743),S(.504,1.153,.93),S(.425,.91,1.045),S(.286,.783,1.119),S(.0,.746,1.154)],.018,gold,7)
 if not dragon:
  for i in range(2):
   x=.598+i*.025;y=1.247-i*.143;z=.691
   node("placa_"+str(i)+("d" if s==1 else "i"),S(.47,y,z),"pecho")
   pr=[S(x-.166,y+.156,z+.131),S(x-.12,y+.141,z-.071),S(x-.069,y+.062,z-.19),S(x-.007,y-.062,z-.263),S(x+.088,y-.171,z-.04),S(x+.041,y-.082,z+.202),S(x-.02,y+.053,z+.212)]
   face(pr,[steel,teal,navy,ink,teal,azure,teal],s*X,.081)
   tube(pr+[pr[0]],.014,gold,6,X)
   tube([p+S(.028,.034,.0) for p in pr[3:6]],.01,high,6,X)
   if i==0:gem(S(.683,y-.023,z-.013),.085,.089,X*s,Z)
use("pecho")
gem(V((0,.765,1.15)),.134,.139)
# Hocico, mandíbula y ojos tienen pivotes por separado.
if not dragon:
 # Cerdas duras más largas en la cruz. La cresta se repliega al embestir.
 use('grupa')
 for s in (-1,1):
  for i in range(4):
   z=-.72-.087*i
   tuft(S(.361-.035*i,1.161,z+.018),S(.465-.041*i,.93-.038*(i%2),z-.139),.095,skin,brown,S(.052,.017,-.016),Z)
 for j in range(4):
  a=V((0,1.313-.032*j,-.681-.108*j))
  tuft(a-Y*.069,a+V((0,.068,-.18)),.088,umber,skin,(0,.033,0))
 node('crin',(0,1.485,.817),'pecho')
 for j in range(7):
  y=1.535+.06*sin(.65*j)
  z=.576+.098*j
  tuft((0,y-.084,z),(0,y+.208+.073*sin(1.88*j),z-.228),.132,deep,sun,(0,.08,.014),X,.83)
  for s in [-1,1]:
   tuft(S(.094,y-.1,z),S(.216,y+.124+.054*cos(2.5*j),z-.197),.093,brown,honey if j%2 else sun,S(.019,.052,.012),X,.9)
 # Cola en tirabuzón con fleco.
 ruta=[V(q) for q in [(0,1.046,-1.105),(.016,1.166,-1.291),(.069,1.094,-1.417),(.101,.951,-1.379),(.091,.957,-1.271),(.023,1.039,-1.291),(-.064,1.02,-1.462),(-.088,.901,-1.524)]]
 padre="grupa"
 for j,nom in enumerate(["cola","cola_media","cola_punta","borla"]):
  a=ruta[2*j];node(nom,a,padre);padre=nom
  if j<3:
   tube([a-.16*(ruta[2*j+1]-a),a,*ruta[2*j+1:2*j+3]],[.028,.043 if j else .061,.036,.033],skin if j<2 else sand,9)
  else:
   for k in [-1,0,1]:
    tuft(a,ruta[-1]+V((.049*k,-.059+.043*k*k,-.042)),.047,dark,sun,V((.017,0,-.025)),X,.98)
 node('cabeza',(0,1.137,1.021),'pecho')
 loft([(0,1.155,.823,.217,.216),(0,1.18,1.007,.397,.387),(0,1.196,1.178,.5,.466),(0,1.174,1.367,.474,.414),(0,1.124,1.542,.382,.344),(0,1.087,1.658,.282,.234),(0,1.055,1.736,.234,.177)],lambda i,j,v: (deep if v[1]>.315 else (brown if v[1]>.06 else (skin if v[1]>-.227 else sun))),18,sm=.43)
 # Frente prominente y pelo de las mejillas
 for s in [-1,1]:
  for j in range(5):
   y=1.471-.117*j;z=1.283+.037*j
   tuft(S(.315,y,z),S(.603-.015*abs(j-2),y-.135-.078*(j%2),z-.317+.038*(j%3)),.163,brown if j<2 else skin,deep if j<3 else sun,S(.077,.046,.013),Y,.88)
   if j>=2:tuft(S(.33,y+.05,z+.064),S(.539,y-.155,z-.043),.095,sun,sand,S(.045,.022,.03),Y,.82)
  for j in range(3):
   tuft(S(.136+j*.072,.937+j*.02,1.504),S(.21+j*.11,.696+.057*j,1.333-.079*j),.114,sun,skin,S(.026,-.03,.044),X,.87)
  tuft(S(.235,1.476,1.393),S(.462,1.596,1.182),.093,sun,honey,S(.029,.033,.013),Y)
 for j in range(3):
  tuft((0,1.509+.058*j,1.463-.078*j),(0,1.784+.074*j,1.226-.095*j),.14,skin,honey if j==0 else sun,(0,.045,.043),X,.73)
 # Mandíbula inferior, labio y lengua.
 node('mandibula',(0,.958,1.326),'cabeza')
 loft([(0,.931,1.235,.203,.124),(0,.899,1.45,.315,.132),(0,.889,1.683,.279,.114),(0,.904,1.876,.218,.077),(0,.928,1.954,.146,.041)],lambda i,j,v: (dark if v[1]>.029 else (honey if v[1]<-.055 else sun)),14)
 egg((0,.972,1.677),(.242,.056,.262),'431C2B',14,5)
 egg((0,1.006,1.73),(.148,.038,.187),'BD5F64',12,5)
 for s in [-1,1]:
  # Los colmillos nacen en el maxilar inferior y describen una media luna.
  path=[S(.226,.909,1.71),S(.314,.913,1.771),S(.407,.955,1.808),S(.483,1.044,1.821),S(.512,1.178,1.805),S(.503,1.301,1.754),S(.459,1.407,1.667)]
  tube(path,[.086,.1,.093,.08,.057,.032,.001],['B57441','D59A57','F2C482','FFDFAC',ivory,'FFFCE5'],13,Y)
  tube([.24*path[1]+.76*path[2],path[2],.74*path[2]+.26*path[3]],[.097,.101,.094],[bronze,gold],12,Y)
  tube([S(.249,.933,1.563),S(.388,1.027,1.619),S(.43,1.144,1.593)],[.071,.046,.001],['E1A65E',ivory],9,Y)
  for j in range(3):
   tuft(S(.097+.049*j,.832,1.76-.08*j),S(.108+.052*j,.73-.049*j,1.68-.079*j),.058,skin,honey,S(.024,0,.018))
 node('garganta',(0,.957,1.482),'cabeza')
 egg((0,.828,1.447),(.217,.144,.119),'391624',12,6)
 use('cabeza')
 loft([(0,1.149,1.465,.328,.244),(0,1.102,1.611,.291,.226),(0,1.066,1.818,.261,.18),(0,1.09,1.929,.248,.153),(0,1.112,2.026,.213,.147)],lambda i,j,v: (sun if v[1]>.091 else (sand if v[1]>-.045 else skin)),16)
 egg((0,.953,1.73),(.244,.036,.221),dark,12,5)
 node('hocico',(0,1.077,1.874),'cabeza')
 loft([(0,1.08,1.884,.217,.125),(0,1.103,1.98,.287,.181),(0,1.111,2.074,.299,.184),(0,1.106,2.121,.263,.156)],['6D3438','BF6A5B','EFA083'],16,sm=.21)
 egg((0,1.107,2.117),(.26,.157,.028),'D98070',18,7)
 for s in [-1,1]:
  egg(S(.116,1.111,2.133),(.066,.091,.022),'A64A4B',10,5)
  egg(S(.114,1.102,2.144),(.047,.072,.018),'401D2F',12,5)
  egg(S(.149,1.219,2.124),(.041,.014,.009),'FFD0A3',8,4)
 for s,L in [(1,'a'),(-1,'b')]:
  node('bigote_'+L,S(.244,1.066,1.796),'cabeza')
  for j in range(3):
   tube([S(.24,1.083-.031*j,1.816),S(.301,1.07-.035*j,1.793),S(.346,1.064-.043*j,1.763)],[.008,.005,.001],cream,5,Y)
  node('oreja_'+L,S(.305,1.466,1.179),'cabeza')
  P=[S(*q) for q in [(.17,1.492,1.251),(.251,1.645,1.188),(.391,1.727,1.104),(.586,1.777,.987),(.546,1.61,1.083),(.517,1.438,1.164),(.358,1.378,1.224)]]
  Q=[p-Z*.091 for p in P]
  face(P,[skin,sun,skin,brown,deep,skin,brown],Z,.044)
  face(Q,brown,-Z,.061)
  for j,p in enumerate(P):face([p,Q[j],Q[j-1],P[j-1]],dark,p-S(.32,1.54,1.15))
  R=[S(.249,1.491,1.29),S(.331,1.602,1.262),S(.526,1.721,1.083),S(.462,1.482,1.235),S(.377,1.446,1.279)]
  face(R,['7C3D3D','D67862','E89775','AD554A','672D35'],Z,.009)
  node('pincel_'+L,S(.338,1.46,1.224),'oreja_'+L)
  for j in range(3):
   tuft(S(.316+.051*j,1.437,1.28),S(.375+.044*j,1.562-.046*j,1.259),.045,sun,honey,S(.021,.018,.027))
else:
 # Cuello arqueado, con escamas del vientre que siguen el giro de la cabeza.
 use('pecho')
 loft([(0,1.19,.561,.352,.28),(0,1.26,.754,.413,.421),(0,1.413,.939,.362,.398),(0,1.557,1.096,.326,.32),(0,1.64,1.226,.257,.243)],lambda i,j,v:cream if v[1]<-.192 else (sun if v[1]>.21 else skin),14,sm=.38)
 for j in range(5):
  p=V((0,.921+.117*j,1.049+.064*j))
  loft([(*(p-Y*.074-Z*.048),.118,.057),(*p,.232-.015*j,.083),(*(p+Y*.084+Z*.039),.205-.017*j,.069)],[sand,cream],10,Y)
 for j in range(4):
  a=V((0,1.417+.107*j,.552+.113*j))
  tuft(a-Y*.11,a+V((0,.233,-.173)),.093,umber,high,(0,.061,.029),X,.82)
 for s in (-1,1):
  use('grupa')
  for j in range(3):
   for i in range(3):
    scute(S(.371-.026*i,.858+.142*j,-.822-.134*i),.143,.081,skin if j<2 else umber,sun,X*s,V((0,-.17,-1)))
  use('pecho')
  for j in range(4):
   scute(S(.427-.024*j,1.004+.143*j,.84+.067*j),.174,.105,umber,sun,s*X,V((0,-.48,-1)))
 # Cola en diez segmentos, rematada con una punta de lanza de cristal.
 T=[(0,1.044,-1.025),(0,.996,-1.261),(0,.897,-1.445),(0,.758,-1.627),(0,.608,-1.832),(0,.498,-2.048),(0,.435,-2.282),(0,.438,-2.52),(0,.489,-2.751),(0,.58,-2.98),(0,.75,-3.321)]
 R=[.239,.216,.19,.17,.151,.133,.111,.092,.078,.057,.008]
 padre='grupa'
 for i,nombre_nodo in enumerate(['cola','cola_media','cola_punta','anillo1','anillo2','anillo3','anillo4','anillo5','anillo6','borla']):
  a,b=V(T[i]),V(T[i+1]);e=b-a
  node(nombre_nodo,a,padre);padre=nombre_nodo
  loft([(*(a-.38*e),.93*R[i],.87*R[i]),(*a,R[i],R[i]),(*b,R[i+1],R[i+1]),(*(b+.33*e),R[i+1]*.75,R[i+1]*.82)],lambda j,k,v:cream if v[1]<-R[i]*.56 else (umber if j==0 else skin),12,None)
  if i<9:
   tuft(a+Y*R[i]*.68,a+Y*(R[i]+.147-.006*i)+e*.59,.083-.004*i,bronze,high,(0,.033,.017),X,.69)
   for s in [-1,1]:
    scute(a+S(.86*R[i],.28*R[i],0),.142,.061-.003*i,sun,skin,X*s,n(e))
  else:
   for s in [-1,1]:
    face([a-Z*.036,a+S(.184,.024,-.052),b-S(0,.037,-.012),a+S(.065,.127,-.183)],[skin,'31D7B2',aqua,high],Y,.071)
    tube([a+S(.169,.026,-.049),b],[.02,.0],gold,6)
   tuft(a-Y*.021,b+Y*.082,.093,sun,'B8FFDB',u=X,f=1.)
 # Dos articulaciones por ala. La costura entre el brazo y los dedos pasa por la muñeca.
 for s,L in [(1,'a'),(-1,'b')]:
  raiz=S(.392,1.421,.773)
  node('ala_'+L,raiz,'pecho')
  def A(x,y,z):return raiz+S(x,y,z)
  hombro=A(.048,.0,-.024)
  codo=A(.569,.093,-.27)
  mano=A(1.141,.199,.162)
  tubo=[A(-.062,.0,-.041),hombro,codo,mano]
  tube(tubo,[.094,.14,.124,.091],[umber,skin,sun],12,Y)
  tube([hombro+Y*.112,codo+Y*.094,mano+Y*.063],[.071,.047,.023],[dark,umber],8,Y)
  tube([.61*hombro+.39*codo,.5*hombro+.5*codo,.4*hombro+.6*codo],[.161,.155,.151],[gold,bronze],10,Y)
  for i in range(3):
   scute(hombro+(codo-hombro)*(.28*i)+Y*.159,.163,.095,skin,honey,Y,X*s)
  # Paño interior. Ambas secciones comparten toda la arista del antebrazo.
  def membrana(P,Q,j):
   # Nervios con arqueo y festón en el borde de fuga.
   base,a=P;otro,b=Q
   def perfil(t,u):
    p=base*(1.-u)+a*u;q=otro*(1.-u)+b*u
    return (1.-t)*p+t*q+Y*(.061*sin(pi*t)*sin(pi*u)) + (mano-(a+b)*.5)*(.118*sin(pi*t)*u**3)
   for k in range(6):
    for i in range(5):
     verts=[perfil(tt/6,uu) for tt,uu in [(k,i*.22),(k+1,i*.22),(k+1,min(1.,(i+1)*.22)),(k,min(1.,(i+1)*.22))]]
     col=(['0A585C','157F76','1EA48A','38C699','82E7A9'] if j%2 else ['10495A','11696E','19877F','24AD96','62DCAA'])[i]
     face(verts,col,Y,.0038)
   tube([perfil(i/7,1.) for i in range(8)],.016,'B0E994',6,Y)
  borde0=A(.253,-.075,-.895)
  borde1=A(.776,-.101,-1.325)
  borde2=A(1.141,-.071,-1.484)
  membrana((hombro,borde0),(codo,borde1),0)
  membrana((codo,borde1),(mano,borde2),1)
  for h,b in [(hombro,borde0),(codo,borde1),(mano,borde2)]:
   tube([h,h*.43+b*.57+Y*.032,b],[.076,.043,.015],umber,8)
   tube([b,b+S(.018,.006,-.082)],[.033,0.],high,7)
  node('ala_'+L+'_punta',mano,'ala_'+L)
  egg(mano,(.124,.118,.147),skin,10,5)
  tube([mano,mano+S(.042,.174,.114),mano+S(.119,.216,.201)],[.094,.051,0.],[gold,ivory],9)
  # Abanico de dedos. Las primeras falanges se levantan en el retorno.
  puntas=[borde2,A(1.754,-.146,-1.619),A(2.509,-.08,-1.433),A(3.061,.027,-1.046),A(3.391,.153,-.364)]
  for j in range(4):
   b=puntas[j+1]
   membrana((mano,puntas[j]),(mano,b),j)
   mid=b*.52+mano*.48+Y*.064
   if j==3:mid+=Z*.143
   tube([mano,mid,b],[.079 if j<3 else .117,.046 if j<3 else .083,.016 if j<3 else .039],[umber,skin],9,Y)
   tube([mano+Y*.055,mid+Y*(.034 if j!=3 else .062),b+Y*.012],[.032,.022,.009],sun if j<3 else honey,7,Y)
   dest=b+n(b-mano)*(.127 if j<3 else .236)+Y*.038
   tube([b-.044*n(b-mano),b,dest],[.035,.04 if j<3 else .061,.0],[gold,ivory],7,Y)
  for k in range(6):
   p=mano+(puntas[-1]-mano)*(.25+k*.112)+Z*.079
   scute(p+Y*.059,.106,.067,umber,honey,Y,s*X)
  node('punta_'+L,puntas[-1],'ala_'+L+'_punta')
 # Cráneo de esmeralda y cuernos en dos coronas
 node('cabeza',(0,1.622,1.128),'pecho')
 loft([(0,1.636,.982,.242,.208),(0,1.697,1.16,.338,.286),(0,1.708,1.355,.453,.378),(0,1.643,1.562,.418,.341),(0,1.594,1.723,.33,.273),(0,1.573,1.809,.225,.208)],lambda i,j,v: (cream if v[1]<-.21 else (umber if v[1]>.27 else skin)),18,sm=.45)
 for s in [-1,1]:
  P=[S(.237,1.91,1.38),S(.319,2.042,1.258),S(.412,2.172,1.093),S(.481,2.289,.912),S(.497,2.421,.815),S(.483,2.517,.782)]
  banded(P,[.136,.124,.089,.058,.031,0.],[bronze,gold,'F0B952','FFDA83',ivory],11)
  tube([P[0]*.4+.6*P[1],P[1],P[1]*.68+P[2]*.32],[.136,.131,.115],[high,bronze],11)
  for k in range(4):
   a=S(.312+.016*sin(k),1.808-.1*k,1.337+.035*k)
   b=S(.645-.039*k,1.988-.215*k,.931-.017*k)
   tuft(a,b,.143,skin if k%2 else umber,sun if k%2 else honey,S(.073,.026,.007),Y,.81)
  for k in range(3):
   a=S(.265+.04*k,1.514-.031*k,1.556-.038*k)
   tuft(a,a+S(.211,-.127-.037*k,-.235),.095,sun,cream if k==2 else honey,S(.044,.012,-.015),Y,.89)
  tube([S(.354,1.418,1.397),S(.49,1.366,1.248),S(.603,1.359,1.039)],[.087,.057,.0],[gold,ivory],10)
  for j in range(3):
   scute(S(.365+.027*j,1.605-.062*j,1.611-.043*j),.098,.045,sun,honey,s*X+Z*.62,V((0,-.54,-1)))
 for i in range(3):
  a=V((0,1.921+.025*i,1.682-.15*i))
  tuft(a-Y*.072,a+V((0,.247+.062*i,-.29)),.129,umber,'43D2A1',(0,.034,.013),X,.94)
 node('mandibula',(0,1.485,1.413),'cabeza')
 loft([(0,1.455,1.341,.236,.111),(0,1.409,1.578,.295,.134),(0,1.396,1.792,.254,.102),(0,1.421,1.965,.237,.076),(0,1.458,2.102,.162,.035)],lambda i,j,v:'622637' if v[1]>.026 else (sand if v[1]<-.079 else cream),14)
 egg((0,1.47,1.78),(.218,.041,.249),'40182D',14,5)
 egg((0,1.504,1.831),(.155,.03,.197),'DE656A',12,5)
 for s in [-1,1]:
  tube([S(.212,1.453,1.887),S(.226,1.534,1.874),S(.209,1.601,1.849)],[.043,.028,.001],ivory,9)
  for j in range(3):
   a=S(.216-.039*j,1.383,1.699-.063*j)
   tuft(a,a+S(.055,-.123-.042*j,-.12),.062,sand,ivory,S(.018,.009,.029))
 node('garganta',(0,1.496,1.579),'cabeza')
 egg((0,1.335,1.511),(.192,.177,.108),'3C1323',12,5)
 use('cabeza')
 loft([(0,1.58,1.537,.28,.204),(0,1.597,1.749,.266,.162),(0,1.576,1.895,.281,.136),(0,1.6,2.048,.239,.137),(0,1.616,2.143,.176,.087)],lambda i,j,v: (honey if v[1]>.127 else (sun if v[1]>-.038 else skin)),16)
 egg((0,1.473,1.818),(.234,.023,.271),dark,14,5)
 for s,L in [(1,'a'),(-1,'b')]:
  for j in range(4):
   z=1.723+.084*j
   tube([S(.238-.014*j,1.496,z),S(.22-.014*j,1.381+.02*j,z-.02)],[.037-.003*j,0.],ivory,8)
  egg(S(.124,1.675,2.088),(.066,.038,.052),umber,10,5)
  egg(S(.124,1.69,2.113),(.043,.027,.033),dark,10,5)
  tube([S(.159,1.663,1.984),S(.171,1.737,1.968),S(.189,1.788,1.917)],[.052,.036,0.],[gold,ivory],9)
  node('oreja_'+L,S(.353,1.799,1.218),'cabeza')
  p=S(.331,1.801,1.251)
  q=[S(.452,2.062,.971),S(.645,1.978,.846),S(.754,1.808,.844),S(.682,1.689,.945),S(.472,1.581,1.074)]
  for k in range(4):
   a,b=q[k:k+2]
   face([p,a,.416*(a+b)+.168*p,b],[umber,skin,sun,umber],Z+X*s,.024)
   tube([p,a],[.043,.009],honey if k==0 else skin,7)
  tube([p,q[-1]],[.041,.003],umber,7)
  node('pincel_'+L,p,'oreja_'+L)
  tube([p,S(.556,1.934,1.029),S(.719,1.978,.751)],[.056,.044,.0],[gold,high],8)
  node('bigote_'+L,S(.22,1.503,1.937),'cabeza')
  tube([S(.22,1.505,1.92),S(.32,1.484,1.92),S(.453,1.511,1.806),S(.538,1.573,1.652)],[.027,.018,.012,.002],[gold,high,high],8,Y)
# Párpado, iris y cejas. Cada ojo se aplana contra el plano de su propia cuenca.
cy=1.718 if dragon else 1.304
cx=.269 if dragon else .279
dz=1.936 if dragon else 1.762
inclin=.677 if dragon else .583
def O(x,y,d=0):return S(cx+x,cy+y,dz-inclin*(cx+x)+d)
def plate(P,d,c,h=.003):face([O(x,y,d) for x,y in P],c,S(inclin,.0,1.),h)
def disco(x,y,rx,ry,d,c,k=12):
 plate([(x+rx*cos(i*2*pi/k),y+ry*sin(i*2*pi/k)) for i in range(k)],d,c)
for s,L in [(1,'a'),(-1,'b')]:
 use("cabeza")
 plate([(-.141,.014),(-.107,.069),(.036,.127),(.153,.079),(.111,-.063),(-.037,-.093),(-.108,-.057)],-.021,umber,.009)
 node('ojo_'+L,O(0,0,.001),'cabeza')
 plate([(-.124,.0),(-.073,.045),(.034,.088),(.138,.107),(.107,.026),(.071,-.036),(-.011,-.074),(-.089,-.052)],.003,black)
 plate([(-.102,-.007),(-.037,.033),(.042,.064),(.094,.059),(.073,.008),(.047,-.028),(-.025,-.056),(-.081,-.035)],.011,'FFF5DB')
 node('iris_'+L,O(0,0,.029),'ojo_'+L)
 disco(-.011,.004,.072,.062,.019,'6A3024')
 disco(-.011,.004,.060,.053,.025,(['B96813','AF4A0F','9E4113','C37B16','EFAD27','F2C746','FFE18F','FFF58E','FFF49F','FFEA5B','FFBE24','F29D11'] if dragon else ['C14B10','B33619','962021','B32111','DD4E1A','ED6817','F89321','FFDB60','FFB142','FFA31F','EB5C13','DB4211']))
 node('pupila_'+L,O(0,0,.032),'iris_'+L)
 if dragon:plate([(-.006,.061),(.014,.013),(.001,-.055),(-.022,-.001)],.034,black)
 else:disco(-.011,.007,.036,.041,.034,black,10)
 use('iris_'+L)
 egg(O(.012,.029,.047),(.014,.014,.012),'FFFFFF',8,5)
 egg(O(-.038,-.013,.046),(.006,.006,.007),'FFFBE7',6,4)
 node('ceja_'+L,O(.005,.086,-.021),'cabeza')
 plate([(-.149,.044),(-.081,.122),(.049,.166),(.173,.127),(.083,.082),(-.048,.053)],.002,umber if dragon else deep,.016)
 plate([(-.115,.058),(.012,.137),(.165,.137),(.046,.111)],.021,honey if dragon else sun)
 use('cabeza')
 piv=V(nodes['cabeza'][0]);ancla=piv+S(.492,.032,.156)
 if dragon:
  linea=[S(0,1.956,1.762),S(.155,1.964,1.67),S(.307,1.911,1.554),S(.401,1.852,1.438),S(.431,1.768,1.286),ancla]
 else:
  linea=[S(.0,1.555,1.556),S(.163,1.576,1.503),S(.279,1.529,1.438),S(.4,1.45,1.358),S(.455,1.346,1.244),ancla]
 tube(linea,.039,navy,8)
 for k in [-1,1]:
  tube([p+S(.017,k*.024,.019) for p in linea],.011,gold if k<0 else high,6)
 ring(ancla,.062,.016,gold,X)
 gem(ancla+S(.014,.095,.043),.043,.067,s*X,Z)
 use('cabeza')
node('parpados',O(-cx,0,-.08),'cabeza')
for s in (1,-1):
 tube([O(-.108,-.009,.028),O(-.061,.006,.028),O(.007,.017,.028),O(.093,.009,.028),O(.124,.001,.028)],[.006,.016,.019,.013,.003],dark,8,Y)
use('cabeza')
p=V((0,1.945,1.777) if dragon else (0,1.543,1.582))
gem(p,.102,.128)
if __name__=='__main__':write(sys.argv[2])
