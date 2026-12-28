"""Lobo de montaña I, Feral Wars. Python 3 con NumPy. Ejes de Godot, Y arriba y Z hacia delante."""
from math import *
import numpy as np, random, sys,json,struct
from pathlib import Path
def V(v):return np.asarray(v,float)
def n(v):return v/max(np.linalg.norm(v),1e-9)
def rgb(c):return V([int(c[j:j+2],16)/255 for j in (0,2,4)]) if isinstance(c,str) else V(c)
seed=random.Random(145)
X,Y,Z=np.eye(3)
skin,sun,honey,umber,brown,deep,dark='444F67 5B6881 98ACC3 2E394E 293247 202738 101725'.split()
cream,ivory,sand,black='D1DAE9 F3F7FF 9BAAC0 11131F'.split()
gold,high,bright,bronze,navy,steel,ink,azure,teal,sea,jewel,aqua='BDCCDF F3E4C1 FFFFFF 737E96 222F56 667FAA 142440 395898 2855A1 4767A4 F2A531 FFE0A3'.split()
leather,hide,tan='673C2B 3B2231 B27948'.split()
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
 D=dict(asset=dict(version="2.0",generator="Feral Wars | Lobo de montaña I"),scene=0,scenes=[dict(nodes=[i for i,s in enumerate(nodes.values()) if not s[1]])],nodes=O,materials=[dict(name="Lobo",doubleSided=True,pbrMetallicRoughness=dict(roughnessFactor=.8,metallicFactor=0))],meshes=M,accessors=A,bufferViews=W,buffers=[dict(byteLength=len(B))])
 j=json.dumps(D,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 Path(path).write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(j)+len(B),len(j),0x4e4f534a)+j+struct.pack('<2I',len(B),0x004e4942)+B)
 print('Nodos',len(O),'triángulos',sum(len(a[2])//3 for a in nodes.values()))
def S(x,y,z):return V((s*x,y,z))
node('cuerpo',(0,1.02,0))
contorno=[(0,.94,-1.135,.052,.112),(0,.94,-1.04,.304,.26),(0,.94,-.78,.445,.335),(0,.951,-.54,.427,.316),(0,.947,-.27,.359,.282),(0,.92,0,.346,.30),(0,.944,.24,.375,.354),(0,.98,.49,.467,.456),(0,1.02,.714,.445,.448),(0,1.019,.92,.32,.365),(0,1.015,1.025,.171,.18)]
tono=lambda i,j,v:cream if v[1]<-.235 else sand if v[1]<-.15 else [sun,skin,skin,skin,skin,sun][j%6]
# Costillas y pelvis se deslizan bajo el faldón, con solape bajo el vientre.
loft([(0,.96,-.65,.27,.18),*contorno[3:7],(0,.98,.49,.34,.285)],tono,16,sm=.35)
node('grupa',(0,.975,-.46),'cuerpo')
loft([*contorno[:5],(0,.944,-.05,.267,.212)],tono,16,sm=.35)
node('pecho',(0,1.04,.4),'cuerpo')
loft([(0,.934,.00,.244,.19),*contorno[6:]],tono,16,sm=.35)
loft([(0,1.13,.492,.354,.276),(0,1.165,.692,.452,.40),(0,1.22,.855,.438,.36),(0,1.29,1.016,.375,.338),(0,1.35,1.155,.27,.28)],lambda i,j,v:sun if v[1]>0 else cream,14)
for s,L in [(1,'D'),(-1,'I')]:
 use('pecho')
 for k in range(4):
  for j in range(3):
   x=.236+j*.067-.015*k;y=1.42-k*.118+j*.023;z=1.045-k*.021-j*.093
   tuft(S(x-.048,y,z-.077),S(x+.092+.024*(j%2),y-.144-.043*(k%2),z-.22),.093,[sun,skin,honey][j] if k<2 else cream,[honey,sun,skin][j] if k<2 else sand,S(.03,.016,0),Z,.84)
 use('grupa')
 for j in range(4):
  z=-1.078+.093*j;x=[.232,.338,.397,.415][j]
  tuft(S(x-.035,1.095,z+.083),S(x+.022,.942-.052*(j%2),z),.068,umber,brown,S(.012,.014,-.009),Z,.55)
 for front in [True,False]:
  t=('del' if front else 'tra')+L
  a=S(.306,1.033,.633) if front else S(.302,.98,-.719)
  b=S(.307,.605,.413) if front else S(.305,.66,-.453)
  c=S(.31,.154,.655) if front else S(.31,.372,-.838)
  p=S(.31,.154,.655 if front else -.739)
  node(t+'_brazo',a,'pecho' if front else 'grupa')
  loft([(*(a+Y*.265),.059,.102),(*(a+Y*.155),.166,.22),(*(a-Y*.061),.191,.219 if front else .264),(*(a*.48+b*.52),.184,.211),(*b,.146,.157),(*(b-Y*.105),.079,.088)],lambda i,j,v:[skin,sun,skin,honey,sun,skin,sun,sun,skin,skin,skin,sun][j%12],12,-Y,sm=.34)
  for j in range(3):
   h=a*.75+b*.25+Z*.105*(j-1)
   tuft(h+S(.144,.107,-.039),h+S(.163,-.075-((j+1)%2)*.08,-.012),.047,brown,umber,S(.04,.015,.018),Z,.46)
  node(t+'_ante',b,t+'_brazo')
  if front:
   loft([(*(b+Y*.098),.097,.124),(*b,.146,.144),(*(b*.52+c*.48),.118,.117),(*c,.112,.114)],[skin,sun,sand],10,-Y)
   wear,low=b*.768+c*.232,b*.29+c*.71
  else:
   loft([(*(b+Y*.086),.1,.128),(*b,.148,.128),(*(b*.55+c*.45),.137,.133),(*c,.091,.104),(*(c-Y*.049),.073,.067)],[skin,sun,skin,sun],10,None)
   node(t+'_corvejon',c,t+'_ante')
   tube([c+Y*.047,c,c*.42+p*.58,p],[.063,.112,.107,.109],[skin,sun,cream],10)
   wear,low=c*.88+p*.12,c*.3+p*.70
  g=low-wear
  tube([wear-g*.065,wear,wear+g*.135,low-g*.17,low,low+g*.075],[.132,.141,.139,.126,.129,.117],[bronze,high,navy,gold,bronze],10)
  gem((wear+low)/2+S(.132,0,0),.044,.056 if front else .043,X*s,Z)
  node(t+'_pie',p,t+('_ante' if front else '_corvejon'))
  loft([(*(p+Y*.084),.094,.104),(*(p+S(0,-.027,.018)),.146,.158),(*(p+S(0,-.106,.043)),.153,.165),(*(p+S(0,-.154,.038)),.124,.136)],[skin,umber,deep],12,-Y)
  for k in [-1,0,1]:
   toe=p+S(.102*k,-.072,.171-.028*abs(k))
   loft([(*(toe+Y*.067),.033,.037),(*(toe+Y*.015),.069,.085),(*(toe-Y*.048),.075,.087),(*(toe-Y*.082),.057,.069)],[sun,sand,brown],8,-Y,sm=.35)
   tuft(toe+Z*.048-Y*.025,toe+Z*.106-Y*.064,.021,sand,cream)
  use('cuerpo')
# Lomo plateado, crin levantada, pecho de pelo tupido.
use("grupa")
loft([(0,1.17,-1.02,.025,.02),(0,1.268,-.85,.092,.038),(0,1.29,-.63,.105,.052),(0,1.23,-.395,.075,.044)],'BCCBDD',10)
use("pecho")
for j in range(6):
 a=V((0,1.42+.027*j,.54+.085*j))
 tuft(a,a+V((0,.158+.042*sin(j*2.5),-.25)),.106,'9DAEC6',ivory,(0,.044,0),X,.57)
for s in [-1,1]:
 for j in range(5):
  a=S(.254+.024*(j%2),1.51-j*.106,.844+j*.043)
  tuft(a,a+S(.248,-.126,-.315+.038*sin(j*4)),.145,['54627C','3D475F','273047','334158',sand][j],deep if j<4 else cream,S(.075,.047,.004),Y,.94)
 for j in range(4):
  tuft(S(.105+.072*j,1.207+.047*j,1.087-.041*j),S(.145+.074*j,.696+.058*j,.984-.04*j),.146,cream,sand,S(.035,-.042,.093),Z,.92)
# Cola en siete segmentos, pabellón blanco en la punta.
T=[(0,1.047,-.964),(0,1.021,-1.151),(0,.936,-1.334),(0,.805,-1.516),(0,.681,-1.707),(0,.596,-1.917),(0,.581,-2.104),(0,.643,-2.287)]
R=[.105,.139,.161,.184,.17,.131,.08,.001]
padre="grupa"
for i,nombre in enumerate(["cola","cola_media","cola_punta","penacho1","penacho2","penacho3","borla"]):
 a,b=V(T[i]),V(T[i+1]); eje=b-a
 node(nombre,a,padre);padre=nombre
 def tinte(j,k,p):
  if i>=5:return cream if p[1]<0 else ivory
  if i==4 and j>=2:return 'D2DBE6'
  return '252D42' if p[1]>.063 else ('96A5BB' if p[1]<-.026 else skin)
 loft([(*(a-.35*eje),.76*R[i],.84*R[i]),(*a,R[i],1.08*R[i]),(*b,R[i+1],1.13*R[i+1]),(*(b+.24*eje),R[i+1]*.62,R[i+1]*.76)],tinte,12,None)
 for j in range(9):
  ang=j*2*pi/9+.17*i
  v=n([sin(ang),cos(ang),-cos(ang)*eje[1]/eje[2]])
  color=ivory if i>=5 else ('333D55' if v[1]>0.3 else ('9DABBD' if v[1]<-.11 else '52607B'))
  tuft(a+v*R[i]*.66,b+eje*(.435+(j%3)*.17)+v*(R[i]+R[i+1])*(.49+.16*(j%2)),R[i]*.49,color,cream if i>=4 else color,v*.04,Y if abs(v[0])>.6 else X)
# Cráneo en cuña y puente nasal, bajo una máscara gris y plata.
node('cabeza',(0,1.322,.953),'pecho')
loft([(0,1.374,.802,.105,.15),(0,1.418,1.012,.333,.314),(0,1.45,1.187,.432,.393),(0,1.427,1.337,.418,.37),(0,1.412,1.443,.354,.304),(0,1.391,1.523,.223,.228),(0,1.364,1.558,.102,.134)],lambda i,j,v:cream if v[1]<-.126 else (deep if v[1]>.22 else skin),18,sm=.42)
# Bascule de mandíbula hasta el extremo del hocico.
node('mandibula',(0,1.211,1.354),'cabeza')
loft([(0,1.189,1.33,.189,.135),(0,1.167,1.51,.21,.101),(0,1.17,1.706,.175,.084),(0,1.191,1.863,.136,.052),(0,1.215,1.901,.093,.02)],lambda i,j,v:'382738' if v[1]>.049 else (ivory if v[1]<-.02 else cream),14)
egg((0,1.219,1.675),(.165,.046,.211),'381C2C',12,6)
egg((0,1.257,1.71),(.121,.026,.172),'CE6065',12,5)
tube([(0,1.279,1.654),(0,1.28,1.79),(0,1.27,1.85)],[.007,.004,.001],'853647',5)
for s in [-1,1]:
 tube([S(.128,1.205,1.796),S(.135,1.259,1.794),S(.116,1.307,1.769)],[.026,.018,.001],ivory,8)
node('garganta',(0,1.209,1.481),'cabeza')
egg((0,1.062,1.427),(.176,.173,.096),'331B2B',12,6)
use('cabeza')
loft([(0,1.346,1.349,.248,.174),(0,1.345,1.50,.245,.147),(0,1.324,1.661,.206,.14),(0,1.326,1.817,.175,.117),(0,1.338,1.916,.123,.085)],lambda i,j,v:('313D54' if v[1]>.09 else (sand if v[1]>.04 else ivory)),14)
egg((0,1.235,1.678),(.194,.034,.217),'2B1A2A',16,5)
loft([(0,1.382,1.834,.086,.043),(0,1.362,1.88,.153,.085),(0,1.349,1.965,.135,.083),(0,1.36,1.999,.088,.04)],lambda i,j,v:'35425A' if v[1]>.05 else '13172A',12)
tube([(0,1.327,1.984),(0,1.24,1.912)],.009,deep,6)
for s in (-1,1):
 egg(S(.073,1.365,1.976),(.035,.023,.019),'060D1A',8,4)
 tuft(S(.029,1.427,1.899),S(.093,1.41,1.953),.012,'90A9BF',ivory,u=Z)
 tube([S(.181,1.263,1.639),S(.173,1.197,1.659),S(.157,1.127,1.648)],[.035,.023,.002],ivory,9)
 tube([S(.22,1.27,1.5),S(.194,1.226,1.647),S(.164,1.231,1.803),S(.117,1.253,1.896),S(.005,1.259,1.917)],[.009,.014,.013,.008,.004],black,6)
 for x,y,z in [(.195,1.31,1.715),(.181,1.277,1.735),(.206,1.281,1.651)]:
  egg(S(x,y,z),(.01,.012,.011),deep,6,4)
# Franja plateada del alfa
for j in range(3):
 tuft(V((0,1.704,1.42-.102*j)),V((0,1.883+.023*j,1.219-.102*j)),.101,'8593B0','CFDAE5',(0,.057,.025),X)
face([(0,1.513,1.566),(.091,1.659,1.494),(0,1.815,1.267),(-.091,1.659,1.494)],['B9CADE','98ACC3','CEDCE7','F0F6FF'],Z,.032)
for s,L in [(1,'a'),(-1,'b')]:
 for x,y,z,x2,y2,z2,w,c,d in [
 (.231,1.602,1.321,.495,1.645,1.013,.122,'68738A','3B445A'),
 (.297,1.531,1.241,.551,1.429,.89,.159,'36405A','232A42'),
 (.319,1.436,1.28,.604,1.277,.938,.152,'525D77','333D56'),
 (.346,1.363,1.34,.599,1.11,1.013,.143,'70829D','44516E'),
 (.298,1.369,1.392,.556,1.28,1.17,.129,'D7E4F1','92A3BE'),
 (.286,1.328,1.362,.534,1.077,1.139,.155,cream,'8F9CB4'),
 (.207,1.28,1.387,.404,1.012,1.155,.147,ivory,cream),
 (.135,1.243,1.391,.225,.94,1.203,.148,cream,sand)]:
  tuft(S(x,y,z),S(x2,y2,z2),w,c,d,S(.044,.004,.032),Y,.85)
 def O(x,y,d=0):return S(x,y,1.616-.398*x+d)
 def plate(P,d,c,h=.002):face([O(x,y,d) for x,y in P],c,S(.39,0,1),h)
 plate([(.072,1.444),(.136,1.505),(.268,1.541),(.334,1.503),(.301,1.365),(.143,1.334),(.094,1.364)],-.012,cream)
 node('ojo_'+L,O(.198,1.442,.002),'cabeza')
 plate([(.077,1.437),(.116,1.481),(.224,1.532),(.343,1.543),(.315,1.474),(.266,1.403),(.163,1.38),(.088,1.397)],.004,black)
 plate([(.102,1.432),(.16,1.468),(.235,1.49),(.295,1.493),(.287,1.459),(.251,1.42),(.161,1.398),(.122,1.402)],.010,ivory)
 node('iris_'+L,O(.193,1.444,.018),'ojo_'+L)
 plate([(.118,1.43),(.16,1.469),(.235,1.493),(.263,1.491),(.264,1.441),(.245,1.413),(.172,1.395),(.128,1.403)],.015,'6F301C')
 plate([(.132,1.43),(.172,1.47),(.231,1.483),(.252,1.467),(.24,1.431),(.202,1.41),(.165,1.405),(.14,1.412)],.019,['ED781D','EA5B14','F69C22','FFCB48','FFF1B8','FFE56A','FFBB28','E97022'])
 node('pupila_'+L,O(.196,1.444,.026),'iris_'+L)
 plate([(.164,1.461),(.197,1.481),(.227,1.465),(.229,1.433),(.211,1.41),(.168,1.412),(.157,1.441)],.026,black)
 use('iris_'+L)
 egg(O(.222,1.461,.04),(.016,.016,.01),ivory,7,4)
 egg(O(.163,1.423,.031),(.007,.007,.005),aqua,6,4)
 node('ceja_'+L,O(.21,1.548,.0),'cabeza')
 plate([(.072,1.463),(.135,1.555),(.27,1.599),(.374,1.567),(.232,1.53)],-.006,brown,.01)
 plate([(.125,1.513),(.242,1.589),(.337,1.559),(.226,1.548)],.001,honey)
 use('cabeza')
 # Carúncula, dos marcas de bigotes y pelo en el mentón.
 if s==1:
  for base_y,end_y,x0,x1 in [(1.348,1.416,.222,.244),(1.486,1.657,.255,.306)]:
   plate([(x0-.014,base_y),(x1-.015,end_y-.018),(x1+.009,end_y),(x0+.009,base_y+.016)],.031,'E6A598',.009)
 node('bigote_'+L,S(.174,1.273,1.738),'cabeza')
 for j in range(2):
  tube([S(.178,1.302-.035*j,1.741),S(.257,1.307-.049*j,1.718),S(.331,1.311-.052*j,1.664)],[.005,.003,.001],cream,4,Y)
 node('oreja_'+L,S(.263,1.646,1.135),'cabeza')
 def ear(x,y,z):return S(x,y,z)
 def borde(x,y):return ear(x,y,1.246-(y-1.58)*.236)
 perfil=[(.078,1.674),(.197,1.909),(.354,2.109),(.392,2.114),(.46,1.938)]
 if s<0:perfil+=[(.462,1.892),(.399,1.844),(.473,1.826)]
 perfil+=[(.473,1.725),(.406,1.538),(.261,1.586)]
 fr=[borde(x,y) for x,y in perfil]
 tr=[p-Z*(.046+(2.114-p[1])*.266) for p in fr]
 face(fr,['202A41','384867','142238','11192C','384564','24314C'],Z,.015)
 face(tr,['53617C','303955','626F89','52607B'], -Z,.048)
 for j in range(len(fr)):
  face([fr[j-1],fr[j],tr[j],tr[j-1]],skin,fr[j]-S(.282,1.756,1.195),.002)
 cara=[(.137,1.681),(.242,1.866),(.363,2.034),(.404,1.919),(.366,1.791),(.405,1.762),(.358,1.647),(.241,1.626)]
 face([borde(x,y)+Z*.024 for x,y in cara],['875565','CB8282','A56472','7D505E','623F53'],Z,.012)
 for j in range(3):
  tuft(S(.181+.072*j,1.64,1.282),S(.274+.051*j,1.814-.052*j,1.251),.06,cream,sand,S(-.005,0,.03))
 node('pincel_'+L,S(.186,1.651,1.225),'oreja_'+L)
 tuft(S(.18,1.643,1.263),S(.284,1.784,1.263),.047,ivory,cream,S(.018,0,.033))
 use('cabeza')
node('parpados',(0,1.44,1.48),'cabeza')
for s in [-1,1]:
 P=lambda x,y:V([x*s,y,1.647-.398*x])
 tube([P(.076,1.436),P(.144,1.456),P(.215,1.462),P(.287,1.451),P(.338,1.436)],[.005,.015,.017,.013,.003],deep,8,Y)
# Guarnición de gala. Dar espacio a las botas y a la cola.
use('cuerpo')
loft([(0,1.17,-.615,.175,.069),(0,1.199,-.405,.354,.112),(0,1.17,-.158,.365,.119),(0,1.194,.118,.35,.143),(0,1.216,.366,.291,.12)],[teal,navy,teal,leather])
loft([(0,1.299,-.321,.175,.10),(0,1.294,-.247,.29,.095),(0,1.271,-.055,.276,.064),(0,1.285,.143,.25,.081),(0,1.338,.238,.168,.111)],[leather,tan,leather,hide],14)
for s in [-1,1]:
 use('cuerpo')
 node('manta_d' if s>0 else 'manta_i',S(.253,1.26,-.32),'cuerpo')
 # Manta índigo, caída turquesa con galón de dos tonos
 def paño(P,C,normal=X):
  face(P,C,normal*s,.006)
  tube(P+[P[0]],.014,gold,6,normal)
 def D(x,y,z):return S(x,y,z)
 for j in range(2):
  t=-.28-.15*j;q=.019*j
  P=[S(.265+q,1.26,t-.26),S(.23+q,1.29,t+.27),S(.37+q,1.151,t+.27),S(.429+q,.925,t+.247),S(.475+q,.807,t),S(.481+q,.923,t-.265),S(.405+q,1.148,t-.27)]
  if j==0: P[4][1]-=.064
  paño(P,navy if not j else teal)
  if j:
   tube([S(.508,.967,t-.244),S(.503,.848,t),S(.461,.964,t+.229)],.01,high,5,X)
   gem(S(.508,1.015,t),.082,.108,s*X,Z)
   for h in [-1.,1.]:
    tube([S(.509,1.113,t+.156*h),S(.526,1.059,t+.104*h),S(.532,.974,t+.095*h),S(.506,.938,t+.067*h)],[.017,.021,.014,.002],high,6,X)
   tube([S(.493,.803,t),S(.493,.744,t),S(.497,.674,t)],[.009,.021,.042],[high,teal],7)
 use('cuerpo')
 # Faldón, cincha y pomo
 tube([S(.181,1.31,-.29),S(.346,1.205,-.31),S(.408,.994,-.259),S(.356,.744,-.233),S(.18,.66,-.211)],.049,hide,8)
 tube([S(.038,1.397,.226),S(.208,1.351,.186),S(.308,1.202,.083),S(.405,1.156,-.097)],.037,leather,9)
 tube([S(.032,1.422,.226),S(.198,1.379,.181),S(.273,1.268,.14)],.016,gold)
 # Estribo. Talón libre, base bajo los dedos
 tube([S(.304,1.232,.112),S(.441,1.236,.147),S(.531,1.211,.192)],.035,leather,8)
 E=[S(.416,.976,.204),S(.428,1.127,.196),S(.534,1.225,.201),S(.648,1.128,.201),S(.654,.976,.205)]
 tube(E,.019,gold,7)
 tube([S(.414,.971,.203),S(.658,.971,.203)],.031,bronze,8,Y)
 tube([S(.414,.964,.224),S(.658,.964,.224)],.015,high,8,Y)
 use('pecho')
 # Placas de la cruz y petral. Se estrechan hacia abajo.
 for j in [1,0]:
  y=1.218-j*.144;z=.627-j*.014;x=.524+j*.019
  plate=[S(x-.174,y+.145,z+.113),S(x-.144,y+.162,z-.09),S(x-.073,y+.056,z-.204),S(x-.039,y-.069,z-.231),S(x+.021,y-.149,z+.01),S(x-.03,y-.067,z+.205),S(x-.071,y+.066,z+.19)]
  # Dos láminas que se superponen como tejas. Se abren bajo el hombro y dejan libre el codo.
  for p in plate:
   p[0]=s*(.741-.542*(p[1]-.93)-.033*j)
  face(plate,[steel,azure,navy,ink,navy,azure,steel],s*X,.085)
  tube(plate+[plate[0]],.018 if not j else .013,gold,6,X)
  a,b,c=plate[3:6]
  tube([p+S(.031,.044,.0) for p in (a,b,c)],.009,high,6,X)
 gem(S(.678,1.219,.63),.073,.092,X*s,Z)
 tube([S(.421,1.242,.751),S(.401,1.027,.891),S(.244,.89,1.016),S(0,.796,1.051)],.063,navy,9)
 tube([S(.425,1.199,.821),S(.4,1.008,.952),S(.24,.861,1.069),S(0,.764,1.104)],.015,gold,7)
 for j in range(3):
  x=.037+j*.074
  tuft(S(x,.91,1.003-j*.017),S(x*1.29,.572+.041*j,.935-.015*j),.085,cream,sand,S(.012,0,.051))
 # Trenzado en las sienes, filigrana y anillas
 use('cabeza')
 A=[S(0,1.645,1.494),S(.186,1.674,1.437),S(.319,1.63,1.379),S(.387,1.554,1.294),S(.452,1.493,1.207),S(.482,1.37,1.131)]
 tube(A,.031,navy,7)
 tube([p+V([s*.017,.019,.017]) for p in A],.011,high)
 tube([p+V([s*.017,-.019,.017]) for p in A],.01,gold)
 face([S(.006,1.62,1.546),S(.14,1.679,1.471),S(.203,1.742,1.383),S(.036,1.701,1.465)],[gold,high,gold,bronze],Z,.015)
 ring(S(.481,1.352,1.109),.061,.015,high,X)
 gem(S(.48,1.459,1.213),.04,.055,s*X,Z)
 use('cuerpo')
use('pecho')
gem(V([0,.84,1.108]),.129,.164)
use('cuerpo')
egg((0,1.427,.245),(.069,.044,.052),gold)
use('cabeza')
gem(V([0,1.656,1.532]),.075,.097)
if __name__=='__main__':write(sys.argv[1])
